"""Resolve the immutable inputs of a producer-selected blueprint review."""

from dataclasses import dataclass
from uuid import UUID

from open_hollywood_engine.artifacts import ArtifactKind
from open_hollywood_engine.workflows import (
    STORY_BLUEPRINT_GRAPH_VERSION,
    STORY_BLUEPRINT_WORKFLOW_NAME,
    ArtifactReferenceState,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from open_hollywood_api.persistence.models import (
    ArtifactVersion,
    HumanDecision,
    WorkflowEvent,
    WorkflowRun,
    langgraph_checkpoints,
)
from open_hollywood_api.services.blueprint_review import (
    REVIEW_EVENTS,
    current_review,
    edit_event,
    planning_sources,
)
from open_hollywood_api.services.planning_edits import COLLECTIONS, SPECIALIST_KINDS

CONTINUATION_EVENT = "workflow.blueprint.continued"


@dataclass(frozen=True)
class SavedBlueprintReview:
    run: WorkflowRun
    checkpoint_id: str
    artifacts: list[ArtifactReferenceState]


def saved_blueprint_review(
    session: Session, version: ArtifactVersion
) -> SavedBlueprintReview | None:
    """Resolve the reviewed critique, integrator inputs, and exact human field overrides."""
    if version.artifact.artifact_type != ArtifactKind.STORY_BLUEPRINT:
        return None
    project_id = version.artifact.project_id
    token = None
    if version.created_by_invocation is None:
        edit = edit_event(session, version.id)
        if edit is None or not (token := edit.payload.get("graph_interrupt_id")):
            return None
        run = edit.workflow_run
    else:
        run = version.created_by_invocation.workflow_run
    if (
        run.project_id != project_id
        or run.workflow_name != STORY_BLUEPRINT_WORKFLOW_NAME
        or run.graph_version != STORY_BLUEPRINT_GRAPH_VERSION
        or run.conversation_id is None
        or "benchmark_campaign_id" in run.input_state
    ):
        return None
    events = session.scalars(
        select(WorkflowEvent)
        .where(WorkflowEvent.workflow_run_id == run.id, WorkflowEvent.event_type.in_(REVIEW_EVENTS))
        .order_by(WorkflowEvent.id)
    ).all()
    for event in events:
        if event.event_type != "workflow.awaiting_approval":
            continue
        review = current_review([event])
        if review and (
            review.graph_interrupt_id == token if token else review.version_id == version.id
        ):
            break
    else:
        return None

    # Older reviews recorded the checkpoint on their decision, including decisions
    # made against an intervening producer edit of the same graph interrupt.
    checkpoint = event.payload.get("checkpoint_id")
    if not checkpoint:
        tokens = [
            r.interrupt_id
            for e in events
            if (r := current_review([e])) and r.graph_interrupt_id == review.graph_interrupt_id
        ]
        checkpoint = session.scalar(
            select(HumanDecision.checkpoint_id).where(
                HumanDecision.workflow_run_id == run.id, HumanDecision.interrupt_id.in_(tokens)
            )
        )
        if not checkpoint and run.current_node == "approval":
            last = current_review(events)
            if last and last.graph_interrupt_id == review.graph_interrupt_id:
                checkpoint = run.checkpoint_id
    if not checkpoint or not session.scalar(
        select(langgraph_checkpoints.c.checkpoint_id).where(
            langgraph_checkpoints.c.thread_id == str(run.id),
            langgraph_checkpoints.c.checkpoint_ns == "",
            langgraph_checkpoints.c.checkpoint_id == checkpoint,
        )
    ):
        return None

    sources = planning_sources(session, version, include_premise_and_brief=True)
    inputs = list(sources.values())
    for section, kind in COLLECTIONS.items():
        if kind not in SPECIALIST_KINDS:
            continue
        items = version.content.get(section)
        if not isinstance(items, list) or not all(
            isinstance(item, dict) and isinstance(item.get("id"), str) for item in items
        ):
            return None
        recorded = {
            v.artifact.artifact_key: v.content for v in inputs if v.artifact.artifact_type == kind
        }
        if recorded != {f"{kind.value}_{item['id']}": item for item in items}:
            return None
    for kind in (ArtifactKind.CREATIVE_BRIEF, ArtifactKind.PREMISE):
        if sum(v.artifact.artifact_type == kind for v in inputs) != 1:
            return None
    critiques = [
        item
        for item in event.payload.get("artifacts", [])
        if item.get("artifact_kind") == ArtifactKind.CRITIQUE
    ]
    if len(critiques) != 1:
        return None
    critique = session.get(ArtifactVersion, UUID(critiques[0]["artifact_version_id"]))
    if critique is None or critique.artifact.artifact_type != ArtifactKind.CRITIQUE:
        return None
    inputs.extend((version, critique))
    if any(v.artifact.project_id != project_id for v in inputs):
        return None
    return SavedBlueprintReview(
        run,
        checkpoint,
        [
            ArtifactReferenceState(
                kind=v.artifact.artifact_type,
                artifact_key=v.artifact.artifact_key,
                version_id=str(v.id),
                schema_version=v.schema_version,
            )
            for v in inputs
        ],
    )
