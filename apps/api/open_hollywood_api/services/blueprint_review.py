"""Local producer edits at the durable Story Blueprint review boundary."""

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID, uuid5

from open_hollywood_engine.artifacts import ArtifactKind, StoryBlueprint
from open_hollywood_engine.evaluations import canonical_sha256
from open_hollywood_engine.workflows import RunPauseReason
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from open_hollywood_api.persistence.models import (
    ArtifactVersion,
    HumanDecision,
    RunStatus,
    WorkflowEvent,
    WorkflowRun,
)

LOGLINE_EDIT = "workflow.blueprint.logline_edited"
REVIEW_EVENTS = ("workflow.awaiting_approval", LOGLINE_EDIT)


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


def save_logline(
    session: Session, run_id: UUID, interrupt_id: str, parent_id: UUID, logline: str
) -> UUID:
    # Reserve the SQLite writer before reading the review. Approval takes the same lock.
    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    run = session.get(WorkflowRun, run_id)
    if run is None:
        raise BlueprintWorkflowRunError(f"unknown workflow run {run_id}")
    logline = logline.strip()
    if not logline:
        raise BlueprintWorkflowRunError("Enter a logline before saving.")
    version_id = uuid5(run_id, f"logline:{interrupt_id}:{parent_id}:{canonical_sha256(logline)}")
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
    if parent.content.get("logline") == logline:
        return parent_id
    content = {**parent.content, "logline": logline}
    try:
        StoryBlueprint.model_validate(content)
    except ValidationError as error:
        raise BlueprintWorkflowRunError(
            "The edited blueprint failed structural validation."
        ) from error
    latest = session.scalar(
        select(func.max(ArtifactVersion.version_number)).where(
            ArtifactVersion.artifact_id == parent.artifact_id
        )
    )
    assert latest is not None
    version = ArtifactVersion(
        id=version_id,
        artifact_id=parent.artifact_id,
        parent_version_id=parent_id,
        version_number=latest + 1,
        schema_version=parent.schema_version,
        content=content,
        content_sha256=canonical_sha256(content),
        change_summary="Producer edited the logline.",
    )
    session.add(version)
    session.add(
        WorkflowEvent(
            workflow_run_id=run_id,
            event_type=LOGLINE_EDIT,
            source="human",
            schema_version="1",
            payload={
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


def edit_event(session: Session, version_id: UUID) -> WorkflowEvent | None:
    return session.scalar(
        select(WorkflowEvent).where(
            WorkflowEvent.event_type == LOGLINE_EDIT,
            WorkflowEvent.source == "human",
            WorkflowEvent.payload["interrupt_id"].as_string() == str(version_id),
        )
    )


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
    """Check the exact approval, then trace any logline edits to their generating run."""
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
            or version.content != {**parent.content, "logline": version.content.get("logline")}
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
