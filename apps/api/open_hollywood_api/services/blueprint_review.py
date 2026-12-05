"""Local producer edits at the durable Story Blueprint review boundary."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid5

from open_hollywood_engine.artifacts import ArtifactKind, StoryBlueprint
from open_hollywood_engine.evaluations import canonical_sha256
from open_hollywood_engine.workflows import RunPauseReason
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from open_hollywood_api.persistence.models import (
    ArtifactVersion,
    HumanDecision,
    RunStatus,
    WorkflowEvent,
    WorkflowRun,
)
from open_hollywood_api.persistence.secret_policy import active_secret_guard
from open_hollywood_api.services.planning_edits import (
    COLLECTIONS,
    SPECIALIST_KINDS,
    BlueprintPlanningEdit,
    PlanningField,
)

LOGLINE_EDIT = "workflow.blueprint.logline_edited"
PLANNING_EDIT = "workflow.blueprint.planning_edited"
REVIEW_EVENTS = ("workflow.awaiting_approval", LOGLINE_EDIT, PLANNING_EDIT)


class BlueprintWorkflowRunError(RuntimeError):
    """Unknown run or conflicting blueprint transition."""


@dataclass(frozen=True)
class BlueprintReview:
    interrupt_id: str
    graph_interrupt_id: str
    version_id: UUID | None


def current_review(events: Sequence[WorkflowEvent]) -> BlueprintReview | None:
    """Read the last published review in the run's ordered event stream."""
    event = next((event for event in reversed(events) if event.event_type in REVIEW_EVENTS), None)
    if event is None:
        return None
    payload = event.payload
    token = payload.get("interrupt_id")
    if not isinstance(token, str):
        return None
    version_id = next(
        (
            UUID(item["artifact_version_id"])
            for item in payload.get("artifacts", ())
            if item.get("artifact_kind") == ArtifactKind.STORY_BLUEPRINT.value
        ),
        None,
    )
    return BlueprintReview(token, payload.get("graph_interrupt_id", token), version_id)


def save_review_edit(
    session: Session,
    run_id: UUID,
    interrupt_id: str,
    parent_id: UUID,
    edit: str | BlueprintPlanningEdit,
) -> UUID:
    # Reserve the SQLite writer before reading the review. Approval takes the same lock.
    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    run = session.get(WorkflowRun, run_id)
    if run is None:
        raise BlueprintWorkflowRunError(f"unknown workflow run {run_id}")
    if isinstance(edit, str):
        edit = edit.strip()
    if not edit:
        raise BlueprintWorkflowRunError("Enter a logline before saving.")
    kind = "logline" if isinstance(edit, str) else "planning"
    data = edit if isinstance(edit, str) else edit.model_dump(mode="json")
    active_secret_guard().ensure_safe(data, destination="blueprint edit")
    version_id = uuid5(run_id, f"{kind}:{interrupt_id}:{parent_id}:{canonical_sha256(data)}")
    if session.get(ArtifactVersion, version_id) is not None:
        return version_id
    review = current_review(run.events)
    if (
        run.status is not RunStatus.PAUSED
        or run.pause_reason is not RunPauseReason.HUMAN_APPROVAL
        or review is None
        or review.interrupt_id != interrupt_id
        or review.version_id != parent_id
        or session.scalar(
            select(HumanDecision.id).where(
                HumanDecision.workflow_run_id == run_id, HumanDecision.interrupt_id == interrupt_id
            )
        )
        is not None
    ):
        raise BlueprintWorkflowRunError(
            "This blueprint review has changed. Reload the workspace to see the current version."
        )
    parent = session.get(ArtifactVersion, parent_id)
    if (
        parent is None
        or parent.artifact.project_id != run.project_id
        or parent.artifact.artifact_type != ArtifactKind.STORY_BLUEPRINT.value
    ):
        raise BlueprintWorkflowRunError("The reviewed blueprint is unavailable.")
    payload: dict[str, Any] = {}
    summary = "Producer edited the logline."
    try:
        if isinstance(edit, str):
            content = {**parent.content, "logline": edit}
            StoryBlueprint.model_validate(content)
        else:
            target = edit.target
            content = target.validate_edit(parent.content, edit.value)
            summary = (
                f"Producer edited {target.item_id or 'world'} · {target.field.replace('_', ' ')}."
            )
            payload["target"] = target.model_dump()
    except ValueError as error:
        raise BlueprintWorkflowRunError(str(error)) from error
    if content == parent.content:
        return parent_id
    if not isinstance(edit, str) and COLLECTIONS.get(edit.target.section) in SPECIALIST_KINDS:
        key = f"{COLLECTIONS[edit.target.section].value}_{edit.target.item_id}"
        source = planning_sources(session, parent).get(key)
        if (
            source is None
            or source.artifact.artifact_type != COLLECTIONS[edit.target.section]
            or source.content != edit.target.item(parent.content)
        ):
            raise BlueprintWorkflowRunError("This planning field has no matching source version.")
        successor = _successor(
            session, source, uuid5(version_id, key), edit.target.item(content), summary
        )
        payload.update(
            source_key=key,
            source_version_id=str(successor.id),
            source_parent_version_id=str(source.id),
        )
        if edit.target.field in {"name", "title"}:
            source.artifact.title = str(edit.value)[:200]
    version = _successor(session, parent, version_id, content, summary)
    session.add(
        WorkflowEvent(
            workflow_run_id=run_id,
            event_type=LOGLINE_EDIT if isinstance(edit, str) else PLANNING_EDIT,
            source="human",
            schema_version="1",
            payload={
                **payload,
                "interrupt_id": str(version_id),
                "graph_interrupt_id": review.graph_interrupt_id,
                "parent_version_id": str(parent_id),
                "version_number": version.version_number,
                "artifacts": [
                    {
                        "artifact_kind": ArtifactKind.STORY_BLUEPRINT.value,
                        "artifact_version_id": str(version_id),
                    }
                ],
            },
        )
    )
    return version_id


def _successor(
    session: Session,
    parent: ArtifactVersion,
    version_id: UUID,
    content: dict[str, Any],
    summary: str,
) -> ArtifactVersion:
    latest = session.scalar(
        select(func.max(ArtifactVersion.version_number)).where(
            ArtifactVersion.artifact_id == parent.artifact_id
        )
    )
    assert latest is not None
    version = ArtifactVersion(
        id=version_id,
        artifact_id=parent.artifact_id,
        parent_version_id=parent.id,
        version_number=latest + 1,
        schema_version=parent.schema_version,
        content=content,
        content_sha256=canonical_sha256(content),
        change_summary=summary,
    )
    session.add(version)
    return version


def planning_sources(
    session: Session, version: ArtifactVersion, *, include_premise_and_brief: bool = False
) -> dict[str, ArtifactVersion]:
    """Start at the integrator's exact inputs, applying the newest human version for each key."""
    sources: dict[str, ArtifactVersion] = {}
    project_id = version.artifact.project_id
    while version.created_by_invocation is None:
        event = edit_event(session, version.id)
        parent = version.parent_version
        if (
            event is None
            or parent is None
            or parent.artifact_id != version.artifact_id
            or parent.version_number >= version.version_number
        ):
            return sources
        source_id = event.payload.get("source_version_id")
        if source_id:
            source = session.get(ArtifactVersion, UUID(source_id))
            if source is not None and source.artifact.project_id == project_id:
                sources.setdefault(source.artifact.artifact_key, source)
        version = parent
    kinds = SPECIALIST_KINDS
    if include_premise_and_brief:
        kinds = kinds | {ArtifactKind.PREMISE, ArtifactKind.CREATIVE_BRIEF}
    for source in version.created_by_invocation.input_versions:
        if source.artifact.project_id == project_id and source.artifact.artifact_type in kinds:
            sources.setdefault(source.artifact.artifact_key, source)
    return sources


def edit_event(session: Session, version_id: UUID) -> WorkflowEvent | None:
    return session.scalar(
        select(WorkflowEvent).where(
            WorkflowEvent.event_type.in_((LOGLINE_EDIT, PLANNING_EDIT)),
            WorkflowEvent.source == "human",
            or_(
                WorkflowEvent.payload["interrupt_id"].as_string() == str(version_id),
                WorkflowEvent.payload["source_version_id"].as_string() == str(version_id),
            ),
        )
    )


def _matches_edit(
    session: Session, event: WorkflowEvent, parent: ArtifactVersion, version: ArtifactVersion
) -> bool:
    if event.event_type == LOGLINE_EDIT:
        return version.content == {**parent.content, "logline": version.content.get("logline")}
    try:
        target = PlanningField.model_validate(event.payload["target"])
        item = target.item(version.content)
        if version.content != target.replace(parent.content, item[target.field]):
            return False
        if COLLECTIONS.get(target.section) not in SPECIALIST_KINDS:
            return True
        key = f"{COLLECTIONS[target.section].value}_{target.item_id}"
        source = session.get(ArtifactVersion, UUID(event.payload["source_version_id"]))
        previous = planning_sources(session, parent).get(key)
        return bool(
            source
            and previous
            and event.payload.get("source_key") == key
            and event.payload.get("source_parent_version_id") == str(previous.id)
            and source.artifact.project_id == version.artifact.project_id
            and source.parent_version_id == previous.id
            and source.artifact_id == previous.artifact_id
            and source.content == item
            and previous.content == target.item(parent.content)
            and canonical_sha256(item) == source.content_sha256
        )
    except (KeyError, TypeError, ValueError):
        return False


def _reviewed_inherited_version(run: WorkflowRun, version: ArtifactVersion) -> bool:
    """An evaluation retry can open a review on a version produced in its parent."""
    if run.parent_workflow_run_id is None or not run.forked_from_checkpoint_id:
        return False
    return any(
        event.event_type == "workflow.awaiting_approval"
        and any(
            ref.get("artifact_version_id") == str(version.id)
            and ref.get("artifact_kind") == ArtifactKind.STORY_BLUEPRINT.value
            for ref in event.payload.get("artifacts", ())
        )
        for event in run.events
    )


def matches_approved_lineage(session: Session, run: WorkflowRun, version: ArtifactVersion) -> bool:
    """Check the exact approval and trace producer edits to the generating invocation."""
    approval = next(
        (e for e in reversed(run.events) if e.event_type == "workflow.blueprint.approved"), None
    )
    if approval is not None and approval.payload["artifact"]["artifact_version_id"] != str(
        version.id
    ):
        return False
    while version.created_by_invocation is None:
        event = edit_event(session, version.id)
        parent = version.parent_version
        if (
            approval is None
            or event is None
            or parent is None
            or event.payload.get("parent_version_id") != str(parent.id)
            or parent.artifact_id != version.artifact_id
            or parent.version_number >= version.version_number
            or not _matches_edit(session, event, parent, version)
            or canonical_sha256(version.content) != version.content_sha256
        ):
            return False
        if event.workflow_run_id != run.id:
            if event.workflow_run.project_id != run.project_id or not _reviewed_inherited_version(
                run, version
            ):
                return False
            run = event.workflow_run
        version = parent
    return version.created_by_invocation.workflow_run_id == run.id or (
        approval is not None
        and version.created_by_invocation.workflow_run.project_id == run.project_id
        and _reviewed_inherited_version(run, version)
    )
