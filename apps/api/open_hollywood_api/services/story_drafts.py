"""Read completed manuscripts and commission an independent production from one of them."""

from datetime import UTC, datetime
from typing import Annotated, Any, Literal, Self
from uuid import UUID, uuid5

from open_hollywood_engine.artifacts import ArtifactKind, SceneDraft, StoryBible, StoryBlueprint
from open_hollywood_engine.evaluations import canonical_sha256
from open_hollywood_engine.workflows import (
    SCENE_PRODUCTION_GRAPH_VERSION,
    SCENE_PRODUCTION_WORKFLOW_NAME,
    RunPauseReason,
)
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from open_hollywood_api.persistence.models import (
    Artifact,
    ArtifactVersion,
    HumanDecision,
    Project,
    RunStatus,
    WorkflowEvent,
    WorkflowRun,
)
from open_hollywood_api.services.blueprint_continuation import saved_blueprint_review
from open_hollywood_api.services.blueprint_review import current_review
from open_hollywood_api.services.creative_preferences import (
    CreativePreference,
    PreferenceChange,
    freeze_preferences,
    save_preference,
    scene_direction,
    visible_preferences,
)
from open_hollywood_api.services.draft_comparison import (
    ParagraphChange,
    Span,
    compare_prose,
    typography_key,
)
from open_hollywood_api.services.draft_passages import (
    DraftError,
    PassageAnchor,
    PassageEdit,
    ProtectedWording,
    WriterPassage,
    replace_passage,
)
from open_hollywood_api.services.exports import ExportNotReadyError, accepted_scene_ids
from open_hollywood_api.services.producer_direction import frozen_plan
from open_hollywood_api.services.rewrite_scope import (
    BranchScopeRequest,
    RewriteResult,
    ScopeOptions,
    ScopePreview,
    estimated_production_cost,
    plan_scope,
    review_copy_id,
)
from open_hollywood_api.services.run_controls import run_usage

type NoteText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
]


class ProducerNote(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    text: NoteText
    scene_number: int | None = Field(default=None, ge=1, le=8)
    passage: PassageAnchor | None = None
    intent: Literal["note", "example"] = "note"

    @model_validator(mode="after")
    def check_scope(self) -> Self:
        if self.intent == "example" and self.passage is None:
            raise ValueError("Select a passage for the example wording.")
        if self.passage and self.scene_number is None:
            raise ValueError("A passage note requires its source scene.")
        return self


class SavedPassageNote(BaseModel):
    id: UUID
    note: ProducerNote


class RewriteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    notes: tuple[ProducerNote, ...] = Field(max_length=3)
    preserve: NoteText | None = None
    preferences_only: bool = False
    scope: ScopeOptions | None = None
    preview_key: str | None = Field(default=None, min_length=64, max_length=64)

    @model_validator(mode="after")
    def check_direction(self) -> Self:
        if self.preferences_only == bool(self.notes):
            raise ValueError(
                "Supply one to three notes or explicitly choose saved preferences alone."
            )
        return self


class BranchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    preserve: NoteText | None = None


class DraftSummary(BaseModel):
    run_id: UUID
    blueprint_version_id: UUID
    source_run_id: UUID | None
    direction: RewriteRequest | None
    can_rewrite: bool
    from_revisited_blueprint: bool = False
    edit: PassageEdit | None = None
    continuity_scenes: list[int] = Field(default_factory=list)


class DraftLibrary(BaseModel):
    drafts: list[DraftSummary]
    current_run_id: UUID | None


class DraftScene(BaseModel):
    version_id: UUID
    scene_id: str
    scene_number: int
    title: str
    prose: str


class StoryDraft(BaseModel):
    run_id: UUID
    blueprint_version_id: UUID
    scenes: list[DraftScene]
    saved_notes: list[SavedPassageNote] = Field(default_factory=list)
    can_revisit_blueprint: bool = False
    suggested_keep: str | None = None
    applied_preferences: list[CreativePreference] = Field(default_factory=list)
    rewrite_result: RewriteResult | None = None


class SceneComparison(BaseModel):
    scene_id: str
    before_title: str | None
    after_title: str | None
    changed: bool
    typography_only: bool = False
    blocks: list[ParagraphChange]


def rewrite_context(
    session: Session,
    run: WorkflowRun,
    scene_id: str,
    number: int,
    *,
    include_source: bool,
    previous_version_id: UUID | None = None,
) -> tuple[dict[str, Any], tuple[UUID, ...]]:
    branch = run.input_state.get("draft_branch")
    frozen = branch or run.input_state["producer_rewrite"]
    notes = () if branch else RewriteRequest.model_validate(frozen["direction"]).notes
    packet: dict[str, Any] = {
        "source_run_id": branch["source_run_id"] if branch else str(run.parent_workflow_run_id),
        "notes": [
            note.text
            for note in notes
            if note.scene_number in (None, number) and note.passage is None
        ],
        "preserve": frozen.get("preserve") if branch else frozen["direction"].get("preserve"),
    }
    versions: list[UUID] = []
    scope = frozen.get("scope_plan", {})
    if scope.get("options", {}).get("impact") in {"story", "full"}:
        related = [
            f"Scene {n.scene_number}: {n.text}"
            for n in notes
            if n.scene_number and n.scene_number != number
        ]
        if branch:
            for row in scope["scenes"]:
                if row["scene_id"] == scene_id:
                    continue
                if detail := branch.get("scene_changes", {}).get(row["scene_id"]):
                    related.append(f"Scene {row['scene_number']} ({row['title']}): {detail}")
            if related:
                versions.append(UUID(run.input_state["approved_blueprint_version_id"]))
        if related:
            packet["related_scene_notes"] = related
    if preferences := [
        entry
        for raw in frozen.get("preferences", [])
        if (entry := scene_direction(CreativePreference.model_validate(raw), scene_id))
    ]:
        packet["creative_preferences"] = preferences
    if branch:
        packet["revisited_blueprint"] = True
        if scope and scope["options"]["impact"] != "full":
            packet["scoped_blueprint"] = True
        packet["source_blueprint_version_id"] = branch["source_blueprint_version_id"]
        versions.append(UUID(branch["source_blueprint_version_id"]))
        if scene_id not in branch["source_scenes"]:
            # A new scene gets its own assignment. Never substitute a different scene by number.
            include_source = False
    if run.input_state.get("producer_review_version"):
        packet["scene_notes"] = [
            note.text for note in notes if note.scene_number == number and note.passage is None
        ]
        packet["whole_story_notes"] = [note.text for note in notes if note.scene_number is None]
    passage_notes = [
        n.model_dump(mode="json") for n in notes if n.passage and n.scene_number == number
    ]
    if passage_notes:
        source = session.get_one(ArtifactVersion, UUID(frozen["source_scenes"][scene_id]))
        for item in passage_notes:
            anchor = item["passage"]
            prose = source.content["prose"]
            item["preceding_text"] = prose[max(0, anchor["start"] - 100) : anchor["start"]]
            item["following_text"] = prose[anchor["end"] : anchor["end"] + 100]
        packet["passage_notes"] = passage_notes
        versions.append(source.id)
    if protected := frozen.get("protected", {}).get(scene_id):
        reference = session.get_one(
            ArtifactVersion, previous_version_id or UUID(frozen["source_scenes"][scene_id])
        )
        src_id = UUID(frozen["source_scenes"][scene_id])
        if previous_version_id and previous_version_id not in (
            src_id,
            review_copy_id(run.id, src_id),
        ):
            protected = _writer_locations(reference)
        prose = reference.content["prose"]
        entries = []
        for i, entry in enumerate(protected):
            lock = ProtectedWording.model_validate(entry)
            lock.check(prose)
            end = lock.start + len(lock.text)
            marker = f"[[KEEP_{reference.id.hex[:12]}_{i + 1}]]"
            while marker in prose:
                marker += "_"
            entries.append(
                WriterPassage(
                    **lock.model_dump(),
                    marker=marker,
                    unique_in_source=prose.find(lock.text) == prose.rfind(lock.text),
                    preceding_text=prose[max(0, lock.start - 100) : lock.start],
                    following_text=prose[end : end + 100],
                ).model_dump()
            )
        packet["protected_wording"] = entries
        versions.append(reference.id)
    if facts := frozen.get("continuity_changes"):
        packet["continuity_changes"] = facts
        versions.extend(UUID(f["scene_version_id"]) for f in facts)
    if include_source:
        scene = session.get(ArtifactVersion, UUID(frozen["source_scenes"][scene_id]))
        if (
            scene is None
            or scene.artifact.project_id != run.project_id
            or scene.artifact.artifact_type != ArtifactKind.SCENE_DRAFT
            or scene.content.get("scene_id") != scene_id
            or (not branch and scene.content.get("scene_number") != number)
        ):
            raise DraftError("The source scene for this rewrite is unavailable.")
        versions.append(scene.id)
        packet["source_scene"] = {
            "version_id": str(scene.id),
            "title": scene.content["title"],
            "prose": scene.content["prose"],
        }
        bible_id = frozen.get("source_bible_version_id")
        if not bible_id and not any(
            f["scene_number"] <= number for f in frozen.get("continuity_changes", [])
        ):
            bible_id = frozen.get("ancestor_bible_version_id")
        if bible_id:
            bible = session.get(ArtifactVersion, UUID(bible_id))
            if (
                bible is None
                or bible.artifact.project_id != run.project_id
                or bible.artifact.artifact_type != ArtifactKind.STORY_BIBLE
            ):
                raise DraftError("The source story bible is unavailable.")
            canon = StoryBible.model_validate(bible.content)
            if (
                str(canon.source_blueprint_version_id)
                != run.input_state["approved_blueprint_version_id"]
            ):
                raise DraftError("The source bible does not match the approved blueprint.")
            scene_matches = any(
                item.scene_id == scene_id and item.artifact_version_id == scene.id
                for item in canon.accepted_scenes
            )
            if scene_matches:
                versions.append(bible.id)
                packet["source_scene_events"] = [
                    e.summary for e in canon.timeline if e.scene_id == scene_id
                ]
            elif frozen.get("source_bible_version_id"):
                raise DraftError("The source bible does not match the selected draft.")
    return packet, tuple(versions)


def _project(session: Session, project_id: UUID) -> Project:
    project = session.get(Project, project_id)
    if project is None:
        raise DraftError("The story project is unavailable.")
    return project


def _can_rewrite(run: WorkflowRun) -> bool:
    return (
        run.conversation_id is not None and run.input_state.get("execution_kind") == "interactive"
    )


def _library(session: Session, project: Project) -> DraftLibrary:
    runs = session.scalars(
        select(WorkflowRun)
        .join(WorkflowRun.events)
        .where(
            WorkflowRun.project_id == project.id,
            WorkflowRun.workflow_name == SCENE_PRODUCTION_WORKFLOW_NAME,
            WorkflowRun.status == RunStatus.SUCCEEDED,
            WorkflowEvent.event_type == "workflow.production.completed",
        )
        .order_by(WorkflowEvent.id)
    ).unique()
    drafts = []
    for run in runs:
        state = run.input_state
        if not state.get("approved_blueprint_version_id"):
            continue
        rewrite = state.get("producer_rewrite")
        edited = state.get("producer_edit", {})
        drafts.append(
            DraftSummary(
                run_id=run.id,
                blueprint_version_id=state["approved_blueprint_version_id"],
                source_run_id=(
                    state["draft_branch"]["source_run_id"]
                    if state.get("draft_branch")
                    else run.parent_workflow_run_id
                    if rewrite or edited
                    else None
                ),
                from_revisited_blueprint=bool(state.get("draft_branch")),
                direction=RewriteRequest.model_validate(rewrite["direction"]) if rewrite else None,
                can_rewrite=_can_rewrite(run),
                edit=edited.get("edit"),
                continuity_scenes=sorted(
                    {c["scene_number"] for c in edited.get("continuity_changes", [])}
                ),
            )
        )
    current = next(
        (d.run_id for d in drafts if str(d.run_id) == project.settings.get("current_draft_run_id")),
        None,
    )
    return DraftLibrary(
        drafts=drafts, current_run_id=current or (drafts[-1].run_id if drafts else None)
    )


def _read(
    session: Session, project_id: UUID, run_id: UUID
) -> tuple[WorkflowRun, StoryDraft, str | None]:
    run = session.get(WorkflowRun, run_id)
    if (
        run is None
        or run.project_id != project_id
        or run.workflow_name != SCENE_PRODUCTION_WORKFLOW_NAME
        or run.status != RunStatus.SUCCEEDED
    ):
        raise DraftError("Choose a completed production from this story.")
    completion = session.scalar(
        select(WorkflowEvent.payload)
        .where(
            WorkflowEvent.workflow_run_id == run.id,
            WorkflowEvent.event_type == "workflow.production.completed",
        )
        .order_by(WorkflowEvent.id.desc())
        .limit(1)
    )
    if not completion or not run.input_state.get("approved_blueprint_version_id"):
        raise DraftError("This production has no recorded manuscript.")
    try:
        ids = accepted_scene_ids(completion)
    except ExportNotReadyError as error:
        raise DraftError(str(error)) from error
    versions = {
        v.id: v
        for v in session.scalars(
            select(ArtifactVersion)
            .join(ArtifactVersion.artifact)
            .where(
                ArtifactVersion.id.in_(ids),
                Artifact.project_id == project_id,
                Artifact.artifact_type == ArtifactKind.SCENE_DRAFT.value,
            )
        )
    }
    if len(versions) != len(ids):
        raise DraftError("An accepted scene from this production is unavailable.")
    scenes = []
    for number, version_id in enumerate(ids, start=1):
        scene = SceneDraft.model_validate(versions[version_id].content)
        if scene.scene_number != number or not scene.is_complete:
            raise DraftError("The saved scene order is incomplete.")
        scenes.append(
            DraftScene(
                version_id=version_id,
                scene_id=scene.scene_id,
                scene_number=number,
                title=scene.title,
                prose=scene.prose,
            )
        )
    return (
        run,
        StoryDraft(
            run_id=run.id,
            blueprint_version_id=run.input_state["approved_blueprint_version_id"],
            scenes=scenes,
            applied_preferences=(
                run.input_state.get("producer_rewrite") or run.input_state.get("draft_branch") or {}
            ).get("preferences", []),
            saved_notes=[
                SavedPassageNote.model_validate(payload)
                for payload in session.scalars(
                    select(WorkflowEvent.payload)
                    .where(
                        WorkflowEvent.workflow_run_id == run.id,
                        WorkflowEvent.event_type == "draft.passage.noted",
                    )
                    .order_by(WorkflowEvent.id)
                )
            ],
        ),
        completion.get("final_story_bible_version_id"),
    )


def _selected_scene(draft: StoryDraft, anchor: PassageAnchor) -> DraftScene:
    scene = next((s for s in draft.scenes if s.version_id == anchor.scene_version_id), None)
    if (
        draft.run_id != anchor.draft_id
        or scene is None
        or anchor.end > len(scene.prose)
        or scene.prose[anchor.start : anchor.end] != anchor.quote
    ):
        raise DraftError("This passage does not match the selected draft. Select the words again.")
    return scene


def _pin_current(session: Session, project: Project) -> None:
    if not project.settings.get("current_draft_run_id"):
        project.settings = {
            **project.settings,
            "current_draft_run_id": str(_library(session, project).current_run_id),
        }


def _production_inputs(source: WorkflowRun) -> dict[str, Any]:
    return {
        k: v
        for k, v in source.input_state.items()
        if k not in {"producer_edit", "producer_rewrite", "draft_branch"}
    }


def _writer_locations(version: ArtifactVersion) -> list[dict[str, Any]]:
    invocation = version.created_by_invocation
    locations = invocation.request_settings.get("protected_output_passages") if invocation else None
    if not isinstance(locations, list) or not locations:
        raise DraftError("The accepted scene is missing its protected passage locations.")
    return locations


def _protections(session: Session, source: WorkflowRun, draft: StoryDraft) -> dict[str, Any]:
    state = source.input_state
    if edit := state.get("producer_edit"):
        return dict(edit["protected"])
    frozen = state.get("producer_rewrite") or state.get("draft_branch") or {}
    protected = frozen.get("protected", {})
    return {
        s.scene_id: (
            protected[s.scene_id]
            if s.version_id in (src_id, review_copy_id(source.id, src_id))
            else _writer_locations(session.get_one(ArtifactVersion, s.version_id))
        )
        for s in draft.scenes
        if s.scene_id in protected
        for src_id in [UUID(frozen["source_scenes"][s.scene_id])]
    }


def freeze_branch_source(
    session: Session, project_id: UUID, draft_id: UUID, request: BranchRequest
) -> dict[str, Any]:
    source, draft, _ = _read(session, project_id, draft_id)
    if not _can_rewrite(source):
        raise DraftError("Choose a completed workspace manuscript to revisit its blueprint.")
    version = session.get(ArtifactVersion, draft.blueprint_version_id)
    if (
        not version
        or version.artifact.project_id != project_id
        or [s.id for s in StoryBlueprint.model_validate(version.content).scene_plans]
        != [s.scene_id for s in draft.scenes]
    ):
        raise DraftError("The selected draft does not match its saved blueprint.")
    _pin_current(session, _project(session, project_id))
    return {
        "source_run_id": str(draft_id),
        "source_blueprint_version_id": str(version.id),
        "source_scenes": {s.scene_id: str(s.version_id) for s in draft.scenes},
        "protected": _protections(session, source, draft),
        "continuity_changes": source.input_state.get("producer_edit", {}).get(
            "continuity_changes", []
        ),
        "preserve": request.preserve,
    }


class StoryDraftStore:
    def __init__(self, sessions: sessionmaker[Session]) -> None:
        self._sessions = sessions

    def library(self, project_id: UUID) -> DraftLibrary:
        with self._sessions() as session:
            return _library(session, _project(session, project_id))

    def preferences(self, project_id: UUID, run_id: UUID) -> list[CreativePreference]:
        with self._sessions() as session:
            run, _, _ = _read(session, project_id, run_id)
            return visible_preferences(session, run)

    def change_preference(
        self, project_id: UUID, run_id: UUID, key: UUID, change: PreferenceChange
    ) -> CreativePreference:
        with self._sessions.begin() as session:
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            run, draft, _ = _read(session, project_id, run_id)
            if not _can_rewrite(run):
                raise DraftError("Choose a completed workspace draft to save a preference.")
            return save_preference(
                session,
                run,
                key,
                change,
                {s.scene_id for s in draft.scenes},
                {n.id for n in draft.saved_notes},
            )

    def read(self, project_id: UUID, run_id: UUID) -> StoryDraft:
        with self._sessions() as session:
            run, draft, _ = _read(session, project_id, run_id)
            frozen = (
                run.input_state.get("producer_rewrite") or run.input_state.get("draft_branch") or {}
            )
            if raw := frozen.get("scope_plan"):
                preview = ScopePreview.model_validate(raw)
                old = {
                    s.scene_id: session.get_one(ArtifactVersion, s.source_version_id).content[
                        "prose"
                    ]
                    for s in preview.scenes
                    if s.source_version_id
                }
                written = {
                    v.content.get("scene_id")
                    for inv in run.invocations
                    if inv.specialist_role == "scene_writer"
                    for v in inv.output_versions
                    if v.artifact.artifact_type == "scene_draft"
                }
                usage = run_usage(run)
                source_id = (
                    UUID(frozen["source_run_id"])
                    if "source_run_id" in frozen
                    else run.parent_workflow_run_id
                )
                if source_id is None:
                    raise DraftError("The source manuscript is unavailable.")
                source = session.get_one(WorkflowRun, source_id)
                draft.rewrite_result = RewriteResult(
                    plan=preview,
                    prose_unchanged=[
                        s.scene_id for s in draft.scenes if old.get(s.scene_id) == s.prose
                    ],
                    writer_scenes=[s.scene_id for s in draft.scenes if s.scene_id in written],
                    model_calls=usage.model_calls,
                    input_tokens=usage.input_tokens,
                    output_tokens=usage.output_tokens,
                    cost_usd=estimated_production_cost(run.invocations),
                    source_model_calls=len(source.invocations),
                    source_cost_usd=estimated_production_cost(source.invocations),
                )
            if _can_rewrite(run):
                version = session.get(ArtifactVersion, draft.blueprint_version_id)
                draft.can_revisit_blueprint = (
                    version is not None
                    and version.artifact.project_id == project_id
                    and saved_blueprint_review(session, version) is not None
                )
                # A direct copyedit inherits its source's most recent keep instruction.
                while run.input_state.get("producer_edit") and run.parent_workflow_run_id:
                    run = session.get_one(WorkflowRun, run.parent_workflow_run_id)
                draft.suggested_keep = run.input_state.get("producer_rewrite", {}).get(
                    "direction", {}
                ).get("preserve") or run.input_state.get("draft_branch", {}).get("preserve")
            return draft

    def compare(self, project_id: UUID, earlier: UUID, later: UUID) -> list[SceneComparison]:
        with self._sessions() as session:
            before = {s.scene_id: s for s in _read(session, project_id, earlier)[1].scenes}
            run, manuscript, _ = _read(session, project_id, later)
            after = {s.scene_id: s for s in manuscript.scenes}
            state = run.input_state if run.parent_workflow_run_id == earlier else {}
        edit = (
            PassageEdit.model_validate(state["producer_edit"]["edit"])
            if "producer_edit" in state
            else None
        )
        spans: dict[UUID, list[Span]] = {}
        if rewrite := state.get("producer_rewrite"):
            for note in RewriteRequest.model_validate(rewrite["direction"]).notes:
                if p := note.passage:
                    spans.setdefault(p.scene_version_id, []).append((p.start, p.end))
            for scene_id, locks in rewrite.get("protected", {}).items():
                for lock in locks:
                    spans.setdefault(before[scene_id].version_id, []).append(
                        (lock["start"], lock["start"] + len(lock["text"]))
                    )
        result = []
        for key in dict.fromkeys((*after, *before)):
            old, new = before.get(key), after.get(key)
            old_text, new_text = old.prose if old else "", new.prose if new else ""
            blocks = compare_prose(
                old_text,
                new_text,
                spans=spans.get(old.version_id, []) if old else [],
                scoped=bool(spans) or edit is not None,
                edit=edit
                if edit and old and edit.passage.scene_version_id == old.version_id
                else None,
            )
            old_title, new_title = old.title if old else None, new.title if new else None
            result.append(
                SceneComparison(
                    scene_id=key,
                    before_title=old_title,
                    after_title=new_title,
                    changed=old_title != new_title or old_text != new_text,
                    typography_only=(old_title != new_title or old_text != new_text)
                    and old is not None
                    and new is not None
                    and typography_key(old_title or "") == typography_key(new_title or "")
                    and typography_key(old_text) == typography_key(new_text),
                    blocks=blocks,
                )
            )
        return result

    def select(self, project_id: UUID, run_id: UUID) -> UUID:
        with self._sessions.begin() as session:
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            project = _project(session, project_id)
            run, _, _ = _read(session, project_id, run_id)
            if run.input_state.get("producer_edit", {}).get("continuity_changes"):
                raise DraftError(
                    "A story fact changed. Complete a continuity rewrite before keeping this draft."
                )
            project.settings = {**project.settings, "current_draft_run_id": str(run_id)}
            return run_id

    def note(
        self, project_id: UUID, source_id: UUID, note_id: UUID, note: ProducerNote
    ) -> SavedPassageNote:
        with self._sessions.begin() as session:
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            run, draft, _ = _read(session, project_id, source_id)
            if not _can_rewrite(run) or note.passage is None:
                raise DraftError("Select a passage in a completed workspace draft.")
            if _selected_scene(draft, note.passage).scene_number != note.scene_number:
                raise DraftError("The passage belongs to a different scene.")
            saved = SavedPassageNote(id=note_id, note=note)
            for existing in draft.saved_notes:
                if existing.id == note_id:
                    if existing != saved:
                        raise DraftError(
                            "This request already belongs to a different passage note."
                        )
                    return existing
            session.add(
                WorkflowEvent(
                    workflow_run_id=run.id,
                    event_type="draft.passage.noted",
                    source="producer",
                    payload=saved.model_dump(mode="json"),
                )
            )
            return saved

    def edit(self, project_id: UUID, source_id: UUID, request_id: UUID, edit: PassageEdit) -> UUID:
        run_id = uuid5(project_id, f"producer-passage-edit:{request_id}")
        body = edit.model_dump(mode="json")
        with self._sessions.begin() as session:
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            project = _project(session, project_id)
            existing = session.get(WorkflowRun, run_id)
            if existing:
                if (
                    existing.parent_workflow_run_id != source_id
                    or existing.input_state.get("producer_edit", {}).get("edit") != body
                ):
                    raise DraftError("This request already belongs to another edit.")
                return run_id
            source, draft, bible_id = _read(session, project_id, source_id)
            if not _can_rewrite(source):
                raise DraftError("Choose a completed workspace story to edit.")
            scene = _selected_scene(draft, edit.passage)
            protected = _protections(session, source, draft)
            prose, locks = replace_passage(
                scene.prose,
                edit,
                [ProtectedWording.model_validate(p) for p in protected.get(scene.scene_id, [])],
            )
            protected[scene.scene_id] = [p.model_dump() for p in locks]
            parent = session.get_one(ArtifactVersion, scene.version_id)
            content = SceneDraft.model_validate({**parent.content, "prose": prose}).model_dump(
                mode="json"
            )
            latest = session.scalar(
                select(func.max(ArtifactVersion.version_number)).where(
                    ArtifactVersion.artifact_id == parent.artifact_id
                )
            )
            successor = ArtifactVersion(
                id=uuid5(run_id, "edited-scene"),
                artifact_id=parent.artifact_id,
                parent_version_id=parent.id,
                version_number=(latest or 0) + 1,
                schema_version=parent.schema_version,
                content=content,
                content_sha256=canonical_sha256(content),
                change_summary="Passage wording supplied by the producer.",
            )
            changes = list(
                source.input_state.get("producer_edit", {}).get("continuity_changes", [])
            )
            if edit.changes_fact:
                changes.append(
                    {
                        "scene_number": scene.scene_number,
                        "scene_version_id": str(successor.id),
                        "before": edit.passage.quote,
                        "after": edit.replacement,
                    }
                )
            _pin_current(session, project)
            now = datetime.now(UTC)
            edited = WorkflowRun(
                id=run_id,
                project_id=project_id,
                conversation_id=source.conversation_id,
                workflow_name=source.workflow_name,
                graph_version=source.graph_version,
                parent_workflow_run_id=source.id,
                status=RunStatus.SUCCEEDED,
                current_node="passage_edit",
                started_at=now,
                completed_at=now,
                budget=dict(source.budget),
                input_state={
                    **_production_inputs(source),
                    "producer_edit": {
                        "edit": body,
                        "ancestor_bible_version_id": bible_id
                        or source.input_state.get("producer_edit", {}).get(
                            "ancestor_bible_version_id"
                        ),
                        "protected": protected,
                        "continuity_changes": changes,
                    },
                },
            )
            session.add_all([successor, edited])
            session.flush()
            session.add(
                WorkflowEvent(
                    workflow_run_id=run_id,
                    event_type="workflow.production.completed",
                    source="producer",
                    payload={
                        "accepted_scene_version_ids": [
                            str(successor.id if s.version_id == parent.id else s.version_id)
                            for s in draft.scenes
                        ]
                    },
                )
            )
            return run_id

    def preview(self, project_id: UUID, source_id: UUID, request: RewriteRequest) -> ScopePreview:
        with self._sessions() as session:
            source, draft, _ = _read(session, project_id, source_id)
            if not _can_rewrite(source):
                raise DraftError("Choose a completed workspace draft.")
            for note in request.notes:
                if note.scene_number and note.scene_number > len(draft.scenes):
                    raise DraftError("Choose a scene from this draft.")
                if (
                    note.passage
                    and _selected_scene(draft, note.passage).scene_number != note.scene_number
                ):
                    raise DraftError("The passage belongs to another scene.")
            preferences = freeze_preferences(session, source, [s.scene_id for s in draft.scenes])
            if not request.notes and not preferences:
                raise DraftError("No active preference applies to this draft.")
            frozen = {
                "direction": request.model_dump(mode="json"),
                "preferences": preferences,
                "source_scenes": {s.scene_id: str(s.version_id) for s in draft.scenes},
                "continuity_changes": source.input_state.get("producer_edit", {}).get(
                    "continuity_changes", []
                ),
            }
            return plan_scope(
                session,
                source,
                session.get_one(ArtifactVersion, draft.blueprint_version_id),
                frozen,
                request.scope or ScopeOptions(impact="full"),
                branch=False,
            )[0]

    def branch_scope(
        self, project_id: UUID, source_id: UUID, review_id: UUID, request: BranchScopeRequest
    ) -> ScopePreview:
        with self._sessions.begin() as session:
            if request.save:
                session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            run = session.get(WorkflowRun, review_id)
            source = session.get(WorkflowRun, source_id)
            if (
                not run
                or not source
                or run.project_id != project_id
                or source.project_id != project_id
            ):
                raise DraftError("Choose a review from this story.")
            branch = run.input_state.get("draft_branch", {})
            review = current_review(run.events)
            if (
                branch.get("source_run_id") != str(source_id)
                or run.pause_reason != RunPauseReason.HUMAN_APPROVAL
                or run.status != RunStatus.PAUSED
                or not review
                or review.version_id != request.version_id
                or session.scalar(
                    select(HumanDecision.id).where(
                        HumanDecision.workflow_run_id == run.id,
                        HumanDecision.interrupt_id == review.interrupt_id,
                    )
                )
            ):
                raise DraftError("The blueprint review changed. Reopen the current version.")
            bp = session.get_one(ArtifactVersion, request.version_id)
            choice = branch.get("scope_choice", {})
            options = request.options or (
                ScopeOptions.model_validate(choice["options"])
                if choice.get("version_id") == str(bp.id)
                else ScopeOptions(impact="full")
            )
            pref = freeze_preferences(session, source, [s["id"] for s in bp.content["scene_plans"]])
            preview, _ = plan_scope(
                session, source, bp, {**branch, "preferences": pref}, options, branch=True
            )
            if request.save:
                run.input_state = {
                    **run.input_state,
                    "draft_branch": {
                        **branch,
                        "scope_choice": {
                            "version_id": str(bp.id),
                            "options": options.model_dump(mode="json"),
                        },
                    },
                }
            return preview

    def commission(
        self, project_id: UUID, source_id: UUID, request_id: UUID, request: RewriteRequest
    ) -> UUID:
        run_id = uuid5(project_id, f"producer-rewrite:{request_id}")
        direction = request.model_dump(mode="json")
        with self._sessions.begin() as session:
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            project = _project(session, project_id)
            existing = session.get(WorkflowRun, run_id)
            if existing:
                if (
                    existing.parent_workflow_run_id != source_id
                    or RewriteRequest.model_validate(
                        existing.input_state["producer_rewrite"]["direction"]
                    )
                    != request
                ):
                    raise DraftError("This request already belongs to another rewrite.")
                return run_id
            source, draft, bible_id = _read(session, project_id, source_id)
            if not _can_rewrite(source):
                raise DraftError("Choose a completed workspace story for a rewrite.")
            blueprint = session.get(ArtifactVersion, draft.blueprint_version_id)
            if blueprint is None or blueprint.artifact.project_id != project_id:
                raise DraftError("The approved blueprint is unavailable.")
            plan = StoryBlueprint.model_validate(blueprint.content)
            if [s.scene_id for s in draft.scenes] != [s.id for s in plan.scene_plans]:
                raise DraftError("The saved scenes do not match the approved blueprint.")
            if any(
                note.scene_number and note.scene_number > len(draft.scenes)
                for note in request.notes
            ):
                raise DraftError("Choose a scene from this draft for each scene note.")
            for note in request.notes:
                if (
                    note.passage
                    and _selected_scene(draft, note.passage).scene_number != note.scene_number
                ):
                    raise DraftError("The passage belongs to a different scene.")
            inputs = _production_inputs(source)
            if "producer_plan_directions" not in inputs:
                approval = session.get_one(WorkflowRun, UUID(inputs["blueprint_workflow_run_id"]))
                if directions := frozen_plan(
                    session, blueprint, approval.input_state.get("draft_branch", {})
                ):
                    inputs["producer_plan_directions"] = directions
            rewrite = {
                "direction": direction,
                "source_scenes": {s.scene_id: str(s.version_id) for s in draft.scenes},
                "source_bible_version_id": bible_id,
                "ancestor_bible_version_id": source.input_state.get("producer_edit", {}).get(
                    "ancestor_bible_version_id"
                ),
                "protected": _protections(session, source, draft),
                "continuity_changes": source.input_state.get("producer_edit", {}).get(
                    "continuity_changes", []
                ),
            }
            preferences = freeze_preferences(session, source, [s.scene_id for s in draft.scenes])
            if preferences:
                rewrite["preferences"] = preferences
            elif not request.notes:
                raise DraftError(
                    "Give a rewrite note or save a preference that applies to this draft."
                )
            if request.scope:
                preview, history = plan_scope(
                    session, source, blueprint, rewrite, request.scope, branch=False
                )
                if request.preview_key and request.preview_key != preview.key:
                    raise DraftError("The rewrite scope changed. Preview it again before starting.")
                rewrite["scope_plan"] = preview.model_dump(mode="json")
                rewrite["reuse_history"] = history
            _pin_current(session, project)
            session.add(
                WorkflowRun(
                    id=run_id,
                    project_id=project_id,
                    conversation_id=source.conversation_id,
                    parent_workflow_run_id=source_id,
                    workflow_name=SCENE_PRODUCTION_WORKFLOW_NAME,
                    graph_version=SCENE_PRODUCTION_GRAPH_VERSION,
                    status=RunStatus.PENDING,
                    input_state={
                        **inputs,
                        "producer_rewrite": rewrite,
                        "producer_review_version": 1,
                    },
                    budget=dict(source.budget),
                )
            )
            return run_id
