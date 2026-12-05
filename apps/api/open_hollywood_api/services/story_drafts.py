"""Read completed manuscripts and commission an independent production from one of them."""

from difflib import SequenceMatcher
from typing import Annotated, Any, Literal
from uuid import UUID, uuid5

from open_hollywood_engine.artifacts import ArtifactKind, SceneDraft, StoryBible, StoryBlueprint
from open_hollywood_engine.workflows import (
    SCENE_PRODUCTION_GRAPH_VERSION,
    SCENE_PRODUCTION_WORKFLOW_NAME,
)
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from open_hollywood_api.persistence.models import (
    Artifact,
    ArtifactVersion,
    Project,
    RunStatus,
    WorkflowEvent,
    WorkflowRun,
)
from open_hollywood_api.services.exports import ExportNotReadyError, accepted_scene_ids


class DraftError(ValueError):
    """The specified completed draft or request cannot be used."""


type NoteText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
]


class ProducerNote(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    text: NoteText
    scene_number: int | None = Field(default=None, ge=1, le=8)


class RewriteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    notes: tuple[ProducerNote, ...] = Field(min_length=1, max_length=3)
    preserve: NoteText | None = None


class DraftSummary(BaseModel):
    run_id: UUID
    blueprint_version_id: UUID
    source_run_id: UUID | None
    direction: RewriteRequest | None
    can_rewrite: bool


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


class ParagraphChange(BaseModel):
    kind: Literal["kept", "removed", "added"]
    paragraphs: list[str]


class SceneComparison(BaseModel):
    scene_id: str
    before_title: str | None
    after_title: str | None
    changed: bool
    blocks: list[ParagraphChange]


def rewrite_context(
    session: Session, run: WorkflowRun, scene_id: str, number: int, *, include_source: bool
) -> tuple[dict[str, Any], tuple[UUID, ...]]:
    frozen = run.input_state["producer_rewrite"]
    request = RewriteRequest.model_validate(frozen["direction"])
    packet: dict[str, Any] = {
        "source_run_id": str(run.parent_workflow_run_id),
        "notes": [note.text for note in request.notes if note.scene_number in (None, number)],
        "preserve": request.preserve,
    }
    versions: list[UUID] = []
    if include_source:
        scene = session.get(ArtifactVersion, UUID(frozen["source_scenes"][scene_id]))
        if (
            scene is None
            or scene.artifact.project_id != run.project_id
            or scene.artifact.artifact_type != ArtifactKind.SCENE_DRAFT
            or scene.content.get("scene_id") != scene_id
            or scene.content.get("scene_number") != number
        ):
            raise DraftError("The source scene for this rewrite is unavailable.")
        versions.append(scene.id)
        packet["source_scene"] = {
            "version_id": str(scene.id),
            "title": scene.content["title"],
            "prose": scene.content["prose"],
        }
        if frozen.get("source_bible_version_id"):
            bible = session.get(ArtifactVersion, UUID(frozen["source_bible_version_id"]))
            if (
                bible is None
                or bible.artifact.project_id != run.project_id
                or bible.artifact.artifact_type != ArtifactKind.STORY_BIBLE
            ):
                raise DraftError("The source story bible is unavailable.")
            canon = StoryBible.model_validate(bible.content)
            if str(canon.source_blueprint_version_id) != run.input_state[
                "approved_blueprint_version_id"
            ] or not any(
                item.scene_id == scene_id and item.artifact_version_id == scene.id
                for item in canon.accepted_scenes
            ):
                raise DraftError("The source bible does not match the selected draft.")
            versions.append(bible.id)
            packet["source_scene_events"] = [
                e.summary for e in canon.timeline if e.scene_id == scene_id
            ]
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
        drafts.append(
            DraftSummary(
                run_id=run.id,
                blueprint_version_id=state["approved_blueprint_version_id"],
                source_run_id=run.parent_workflow_run_id if rewrite else None,
                direction=RewriteRequest.model_validate(rewrite["direction"]) if rewrite else None,
                can_rewrite=_can_rewrite(run),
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
        ),
        completion.get("final_story_bible_version_id"),
    )


class StoryDraftStore:
    def __init__(self, sessions: sessionmaker[Session]) -> None:
        self._sessions = sessions

    def library(self, project_id: UUID) -> DraftLibrary:
        with self._sessions() as session:
            return _library(session, _project(session, project_id))

    def read(self, project_id: UUID, run_id: UUID) -> StoryDraft:
        with self._sessions() as session:
            return _read(session, project_id, run_id)[1]

    def compare(self, project_id: UUID, earlier: UUID, later: UUID) -> list[SceneComparison]:
        with self._sessions() as session:
            before = {s.scene_id: s for s in _read(session, project_id, earlier)[1].scenes}
            after = {s.scene_id: s for s in _read(session, project_id, later)[1].scenes}
        result = []
        for key in dict.fromkeys((*after, *before)):
            old, new = before.get(key), after.get(key)
            old_text = old.prose.splitlines() if old else []
            new_text = new.prose.splitlines() if new else []
            blocks = []
            for op, i, j, k, end in SequenceMatcher(
                None, old_text, new_text, autojunk=False
            ).get_opcodes():
                if op == "equal":
                    blocks.append(ParagraphChange(kind="kept", paragraphs=old_text[i:j]))
                if op in ("delete", "replace"):
                    blocks.append(ParagraphChange(kind="removed", paragraphs=old_text[i:j]))
                if op in ("insert", "replace"):
                    blocks.append(ParagraphChange(kind="added", paragraphs=new_text[k:end]))
            old_title, new_title = old.title if old else None, new.title if new else None
            result.append(
                SceneComparison(
                    scene_id=key,
                    before_title=old_title,
                    after_title=new_title,
                    changed=old_title != new_title or old_text != new_text,
                    blocks=blocks,
                )
            )
        return result

    def select(self, project_id: UUID, run_id: UUID) -> UUID:
        with self._sessions.begin() as session:
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            project = _project(session, project_id)
            _read(session, project_id, run_id)
            project.settings = {**project.settings, "current_draft_run_id": str(run_id)}
            return run_id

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
                    or existing.input_state.get("producer_rewrite", {}).get("direction")
                    != direction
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
            rewrite = {
                "direction": direction,
                "source_scenes": {s.scene_id: str(s.version_id) for s in draft.scenes},
                "source_bible_version_id": bible_id,
            }
            if not project.settings.get("current_draft_run_id"):
                project.settings = {
                    **project.settings,
                    "current_draft_run_id": str(_library(session, project).current_run_id),
                }
            session.add(
                WorkflowRun(
                    id=run_id,
                    project_id=project_id,
                    conversation_id=source.conversation_id,
                    parent_workflow_run_id=source_id,
                    workflow_name=SCENE_PRODUCTION_WORKFLOW_NAME,
                    graph_version=SCENE_PRODUCTION_GRAPH_VERSION,
                    status=RunStatus.PENDING,
                    input_state={**source.input_state, "producer_rewrite": rewrite},
                    budget=dict(source.budget),
                )
            )
            return run_id
