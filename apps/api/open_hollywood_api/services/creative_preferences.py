"""Explicit, project-local producer preferences and immutable writing-run snapshots."""

from typing import Annotated, Any, Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from open_hollywood_api.persistence.models import WorkflowEvent, WorkflowRun
from open_hollywood_api.services.draft_passages import DraftError

type DirectionText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=360)
]
type ExampleText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=240)
]
type SceneId = Annotated[str, StringConstraints(min_length=1, max_length=200)]
MAX_ACTIVE = 6
EVENT = "draft.preference.saved"


class PreferenceExample(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: Literal["follow", "avoid"]
    wording: ExampleText
    reason: ExampleText


class SceneException(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    scene_id: SceneId
    # An empty replacement suspends the preference in this scene.
    instead: DirectionText | None = None


class PreferenceValue(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    text: DirectionText
    scope: Literal["story", "branch"] = "story"
    scene_id: SceneId | None = None
    exception: SceneException | None = None
    example: PreferenceExample | None = None
    retired: bool = False

    @model_validator(mode="after")
    def validate_scope(self) -> Self:
        if self.scene_id and self.exception:
            raise ValueError("Use a scene restriction or a scene exception.")
        return self


class PreferenceChange(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    expected_version: int = Field(ge=0)
    value: PreferenceValue
    source_note_id: UUID | None = None


class CreativePreference(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: UUID
    version: int
    source_draft_id: UUID
    source_note_id: UUID | None = None
    value: PreferenceValue


def _latest(session: Session, project_id: UUID) -> dict[UUID, CreativePreference]:
    rows = session.scalars(
        select(WorkflowEvent.payload)
        .join(WorkflowRun)
        .where(WorkflowRun.project_id == project_id, WorkflowEvent.event_type == EVENT)
        .order_by(WorkflowEvent.id.desc())
    )
    latest = {}
    for row in rows:
        key = UUID(row["id"])
        if key not in latest:
            latest[key] = CreativePreference.model_validate(row)
    return latest


def _ancestry(session: Session, source: WorkflowRun) -> set[UUID]:
    ids: set[UUID] = set()
    run: WorkflowRun | None = source
    while run and run.project_id == source.project_id and run.id not in ids:
        ids.add(run.id)
        state = run.input_state
        parent: UUID | None
        if branch := state.get("draft_branch"):
            parent = UUID(branch["source_run_id"])
        elif state.get("producer_rewrite") or state.get("producer_edit"):
            parent = run.parent_workflow_run_id
        else:
            break
        run = session.get(WorkflowRun, parent) if parent else None
    return ids


def visible_preferences(session: Session, source: WorkflowRun) -> list[CreativePreference]:
    entries = _latest(session, source.project_id).values()
    ancestors = (
        _ancestry(session, source) if any(p.value.scope == "branch" for p in entries) else set()
    )
    return [p for p in entries if p.value.scope == "story" or p.source_draft_id in ancestors]


def scene_direction(pref: CreativePreference, scene_id: str) -> dict[str, Any] | None:
    v = pref.value
    if v.retired or (v.scene_id and v.scene_id != scene_id):
        return None
    entry: dict[str, Any] = {"id": str(pref.id), "version": pref.version}
    if v.exception and v.exception.scene_id == scene_id:
        return {**entry, "text": v.exception.instead} if v.exception.instead else None
    entry["text"] = v.text
    if v.example:
        entry["example"] = v.example.model_dump()
    return entry


def freeze_preferences(
    session: Session, source: WorkflowRun, scene_ids: list[str]
) -> list[dict[str, Any]]:
    return [
        p.model_dump(mode="json")
        for p in visible_preferences(session, source)
        if any(scene_direction(p, scene_id) for scene_id in scene_ids)
    ]


def save_preference(
    session: Session,
    source: WorkflowRun,
    key: UUID,
    change: PreferenceChange,
    scene_ids: set[str],
    note_ids: set[UUID],
) -> CreativePreference:
    latest = _latest(session, source.project_id)
    previous = latest.get(key)
    if (
        previous
        and (previous.value.scope == "branch" or change.value.scope == "branch")
        and previous.source_draft_id not in _ancestry(session, source)
    ):
        raise DraftError("Open a draft on this preference’s branch to change it.")
    if previous and change.source_note_id != previous.source_note_id:
        raise DraftError("The source note of a preference cannot change.")
    if previous and change.expected_version == 0 and previous.source_draft_id != source.id:
        raise DraftError("This preference was created on a different draft.")
    if not previous and change.source_note_id and change.source_note_id not in note_ids:
        raise DraftError("Choose a saved note from this draft.")
    if (
        previous
        and previous.version in {change.expected_version, change.expected_version + 1}
        and previous.value == change.value
    ):
        return previous
    if (previous.version if previous else 0) != change.expected_version:
        raise DraftError("This preference changed. Reload its latest version before editing.")
    v = change.value
    # Retiring a preference must still work after its scene has been removed.
    if not v.retired:
        for scene_id in [v.scene_id, v.exception.scene_id if v.exception else None]:
            if scene_id and scene_id not in scene_ids:
                raise DraftError("Choose a scene in the displayed draft.")
        if sum(not p.value.retired for p in latest.values() if p.id != key) >= MAX_ACTIVE:
            raise DraftError(
                "This story has six active preferences. Retire one before saving another."
            )
    saved = CreativePreference(
        id=key,
        version=change.expected_version + 1,
        source_draft_id=previous.source_draft_id if previous else source.id,
        source_note_id=change.source_note_id,
        value=v,
    )
    session.add(
        WorkflowEvent(
            workflow_run_id=source.id,
            source="producer",
            event_type=EVENT,
            payload=saved.model_dump(mode="json"),
        )
    )
    return saved
