"""Read-only persisted workspace queries for the local React client."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, overload
from uuid import UUID, uuid4

from open_hollywood_engine.evaluations import canonical_sha256
from open_hollywood_engine.workflows import (
    BLUEPRINT_RETRYABLE_NODES,
    DEFAULT_MAX_GRAPH_STEPS,
    SCENE_PRODUCTION_GRAPH_VERSION,
    SCENE_PRODUCTION_WORKFLOW_NAME,
    STORY_BLUEPRINT_GRAPH_VERSION,
    STORY_BLUEPRINT_WORKFLOW_NAME,
    ProductionNode,
    RunBudget,
    RunPauseReason,
)
from sqlalchemy import delete, insert, or_, select, update
from sqlalchemy.orm import Session, joinedload, selectinload, sessionmaker

from open_hollywood_api.persistence.models import (
    AgentInvocation,
    Artifact,
    ArtifactVersion,
    Conversation,
    Evaluation,
    InvocationStatus,
    Message,
    MessageRole,
    Project,
    RunStatus,
    WorkflowEvent,
    WorkflowRun,
    agent_invocation_inputs,
    langgraph_checkpoints,
    langgraph_writes,
    project_deletion_requests,
)
from open_hollywood_api.services.blueprint_continuation import saved_blueprint_review
from open_hollywood_api.services.blueprint_review import (
    LOGLINE_EDIT,
    current_review,
    edit_event,
    planning_sources,
)
from open_hollywood_api.services.producer_direction import (
    BlueprintWarning,
    opening_warning,
    planning_basis,
    review_warnings,
)
from open_hollywood_api.services.run_controls import run_usage
from open_hollywood_api.services.story_drafts import StoryDraftStore
from open_hollywood_api.story_intake import STORY_REFERENCE, StoryAttachment


@dataclass(frozen=True, slots=True)
class ProjectSummaryRecord:
    """One project card backed by persisted counts and latest run state."""

    id: UUID
    name: str
    description: str | None
    story_format: str
    status: str
    updated_at: datetime
    conversation_count: int
    artifact_count: int
    latest_workflow_run_id: UUID | None
    latest_workflow_name: str | None
    latest_workflow_node: str | None
    latest_workflow_status: str | None


@dataclass(frozen=True, slots=True)
class MessageRecord:
    """One ordered persisted chat message."""

    id: UUID
    workflow_run_id: UUID | None
    sequence_number: int
    role: str
    content: str
    attachment_name: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ConversationRecord:
    """One project conversation and its ordered messages."""

    id: UUID
    title: str
    status: str
    messages: tuple[MessageRecord, ...]


@dataclass(frozen=True, slots=True)
class WorkflowRunRecord:
    """UI-safe workflow status without checkpoint or prompt content."""

    id: UUID
    parent_workflow_run_id: UUID | None
    workflow_name: str
    graph_version: str
    status: str
    pause_reason: str | None
    current_node: str | None
    active_interrupt_id: str | None
    review_blueprint_version_id: UUID | None
    review_warnings: list[BlueprintWarning]
    branch_source_draft_id: UUID | None
    final_story_bible_version_id: UUID | None
    approved_blueprint_version_id: str | None
    accepted_scene_version_ids: tuple[str, ...]
    started_at: datetime | None
    completed_at: datetime | None
    updated_at: datetime
    error_code: str | None
    error_message: str | None
    failure_detail: str | None
    budget: dict[str, int | str]
    usage: dict[str, int | str]
    retryable_nodes: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ArtifactVersionSummaryRecord:
    """Immutable version metadata used by the inspector selector."""

    id: UUID
    version_number: int
    parent_version_id: UUID | None
    schema_version: str
    change_summary: str | None
    created_at: datetime
    specialist_role: str | None
    provider: str | None
    model_identifier: str | None


@dataclass(frozen=True, slots=True)
class ArtifactRecord:
    """Logical artifact with newest-first immutable version history."""

    id: UUID
    artifact_key: str
    artifact_type: str
    title: str
    status: str
    active_version_id: UUID | None
    versions: tuple[ArtifactVersionSummaryRecord, ...]


@dataclass(frozen=True, slots=True)
class ProjectWorkspaceRecord:
    """Complete persisted project shell, excluding full artifact bodies."""

    project: ProjectSummaryRecord
    request_summary: str | None
    conversations: tuple[ConversationRecord, ...]
    workflow_runs: tuple[WorkflowRunRecord, ...]
    artifacts: tuple[ArtifactRecord, ...]
    current_draft_run_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class EvaluationRecord:
    """Human-facing evaluation attached to one immutable version."""

    id: UUID
    rubric_name: str
    rubric_version: str
    scores: dict[str, Any]
    weighted_score: Decimal | None
    summary: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ArtifactVersionDetailRecord:
    """Full content and provenance for one immutable artifact version."""

    artifact: ArtifactRecord
    selected_version: ArtifactVersionSummaryRecord
    content: dict[str, Any]
    content_sha256: str
    evaluations: tuple[EvaluationRecord, ...]
    previous_logline: str | None = None
    planning_sources: dict[str, UUID] | None = None
    producer_field: str | None = None
    can_continue_blueprint: bool = False


@dataclass(frozen=True, slots=True)
class CreatedStoryProjectRecord:
    """Identifiers for one idempotently persisted first-premise command."""

    project_id: UUID
    workflow_run_id: UUID
    status: str


class WorkspaceProjectNotFoundError(LookupError):
    """Raised when a requested project does not exist."""


class WorkspaceArtifactVersionNotFoundError(LookupError):
    """Raised when a requested artifact version does not exist."""


class WorkspaceRequestConflictError(RuntimeError):
    """Raised when an intake request ID is reused with different content."""


class WorkspaceProjectActiveError(RuntimeError):
    """Raised when deletion would race an executable workflow run."""


class WorkspaceProjectReferencedError(RuntimeError):
    """Raised when another project depends on the project's artifact lineage."""


class WorkspaceStore:
    """Read and create persisted workspace records through one boundary."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory
        self.drafts = StoryDraftStore(session_factory)

    def list_projects(self) -> tuple[ProjectSummaryRecord, ...]:
        """Return newest-updated projects with durable workspace counts."""
        with self._session_factory() as session:
            projects = session.scalars(
                select(Project)
                .options(
                    selectinload(Project.conversations),
                    selectinload(Project.artifacts),
                    selectinload(Project.workflow_runs),
                )
                .order_by(Project.updated_at.desc(), Project.name, Project.id)
            ).all()
            return tuple(_project_summary(project) for project in projects)

    def create_story_project(
        self,
        *,
        request_id: UUID,
        premise: str,
        title: str | None,
        attachment: StoryAttachment | None = None,
    ) -> CreatedStoryProjectRecord:
        """Persist one project, conversation, premise, and queued blueprint run."""
        attachment_attributes = (
            {
                "attachment_name": attachment.filename,
                "attachment_sha256": canonical_sha256(attachment.model_dump()),
            }
            if attachment is not None
            else {}
        )
        title_source = premise or "Untitled story"
        if attachment is not None and not premise:
            title_source = attachment.filename.rsplit(".", 1)[0]
        working_title = title or _working_title(title_source)
        with self._session_factory.begin() as session:
            existing_run = session.scalar(
                select(WorkflowRun)
                .where(WorkflowRun.id == request_id)
                .options(
                    joinedload(WorkflowRun.project),
                    joinedload(WorkflowRun.conversation).selectinload(Conversation.messages),
                )
            )
            if existing_run is not None:
                _require_matching_intake(
                    existing_run,
                    premise=premise,
                    title=working_title,
                    attachment_sha256=attachment_attributes.get("attachment_sha256"),
                )
                return CreatedStoryProjectRecord(
                    project_id=existing_run.project_id,
                    workflow_run_id=existing_run.id,
                    status=existing_run.status.value,
                )

            project = Project(
                name=working_title,
                story_format="short_prose",
            )
            conversation = Conversation(
                project=project,
                title="Story development",
            )
            input_state: dict[str, object] = {"premise_message_sequence": 1}
            if attachment is not None:
                version = ArtifactVersion(
                    id=uuid4(),
                    artifact=Artifact(
                        project=project,
                        artifact_key=STORY_REFERENCE,
                        artifact_type=STORY_REFERENCE,
                        title=attachment.filename,
                    ),
                    version_number=1,
                    schema_version="1",
                    content=attachment.model_dump(),
                    content_sha256=attachment_attributes["attachment_sha256"],
                )
                session.add(version)
                input_state["story_reference_version_id"] = str(version.id)
            workflow_run = WorkflowRun(
                id=request_id,
                project=project,
                conversation=conversation,
                workflow_name=STORY_BLUEPRINT_WORKFLOW_NAME,
                graph_version=STORY_BLUEPRINT_GRAPH_VERSION,
                status=RunStatus.PENDING,
                input_state=input_state,
                budget={},
            )
            conversation.messages.append(
                Message(
                    sequence_number=1,
                    role=MessageRole.USER,
                    content=premise,
                    attributes=attachment_attributes,
                    workflow_run=workflow_run,
                )
            )
            workflow_run.events.append(
                WorkflowEvent(
                    event_type="workflow.queued",
                    source="intake",
                    payload={"workflow": STORY_BLUEPRINT_WORKFLOW_NAME},
                )
            )
            session.add(project)
            session.flush()
            return CreatedStoryProjectRecord(
                project_id=project.id,
                workflow_run_id=workflow_run.id,
                status=workflow_run.status.value,
            )

    def delete_project(self, project_id: UUID) -> None:
        """Delete one stopped story and all of its durable local data."""
        with self._session_factory.begin() as session:
            project_exists = session.scalar(select(Project.id).where(Project.id == project_id))
            if project_exists is None:
                raise WorkspaceProjectNotFoundError(str(project_id))

            run_ids = tuple(
                session.scalars(select(WorkflowRun.id).where(WorkflowRun.project_id == project_id))
            )
            active_run = session.scalar(
                select(WorkflowRun.id)
                .where(
                    WorkflowRun.project_id == project_id,
                    WorkflowRun.status.in_((RunStatus.PENDING, RunStatus.RUNNING)),
                )
                .limit(1)
            )
            if active_run is not None:
                raise WorkspaceProjectActiveError(str(project_id))

            artifact_version_ids = (
                select(ArtifactVersion.id).join(Artifact).where(Artifact.project_id == project_id)
            )
            invocation_ids = (
                select(AgentInvocation.id)
                .join(WorkflowRun)
                .where(WorkflowRun.project_id == project_id)
            )
            external_reference = session.scalar(
                select(AgentInvocation.id)
                .join(
                    agent_invocation_inputs,
                    agent_invocation_inputs.c.agent_invocation_id == AgentInvocation.id,
                )
                .join(WorkflowRun)
                .where(
                    agent_invocation_inputs.c.artifact_version_id.in_(artifact_version_ids),
                    WorkflowRun.project_id != project_id,
                )
                .limit(1)
            )
            if external_reference is not None:
                raise WorkspaceProjectReferencedError(str(project_id))

            session.execute(insert(project_deletion_requests).values(project_id=project_id))

            if run_ids:
                checkpoint_threads = tuple(str(run_id) for run_id in run_ids)
                session.execute(
                    delete(langgraph_writes).where(
                        langgraph_writes.c.thread_id.in_(checkpoint_threads)
                    )
                )
                session.execute(
                    delete(langgraph_checkpoints).where(
                        langgraph_checkpoints.c.thread_id.in_(checkpoint_threads)
                    )
                )
                # Workflow events are append-only during a story's lifetime. A
                # user-requested project teardown removes their owning aggregate.
                session.execute(
                    delete(WorkflowEvent).where(WorkflowEvent.workflow_run_id.in_(run_ids))
                )

            session.execute(
                delete(agent_invocation_inputs).where(
                    or_(
                        agent_invocation_inputs.c.artifact_version_id.in_(artifact_version_ids),
                        agent_invocation_inputs.c.agent_invocation_id.in_(invocation_ids),
                    )
                )
            )
            # Parent links are restrictive by design for ordinary immutable
            # version operations. Clear only the links inside this aggregate so
            # SQLite can cascade the explicit whole-project deletion.
            session.execute(
                update(ArtifactVersion)
                .where(ArtifactVersion.id.in_(artifact_version_ids))
                .values(parent_version_id=None)
            )
            session.execute(delete(Project).where(Project.id == project_id))

    def get_project_workspace(self, project_id: UUID) -> ProjectWorkspaceRecord:
        """Load one complete workspace shell from SQLite."""
        with self._session_factory() as session:
            project = session.scalar(
                select(Project)
                .where(Project.id == project_id)
                .options(
                    selectinload(Project.conversations).selectinload(Conversation.messages),
                    selectinload(Project.workflow_runs).selectinload(WorkflowRun.events),
                    selectinload(Project.workflow_runs).selectinload(WorkflowRun.invocations),
                    selectinload(Project.artifacts)
                    .selectinload(Artifact.versions)
                    .joinedload(ArtifactVersion.created_by_invocation),
                )
            )
            if project is None:
                raise WorkspaceProjectNotFoundError(str(project_id))
            bases: dict[UUID, ArtifactVersion] = {}
            return ProjectWorkspaceRecord(
                project=_project_summary(project),
                current_draft_run_id=UUID(project.settings["current_draft_run_id"])
                if project.settings.get("current_draft_run_id")
                else None,
                request_summary=_request_summary(project),
                conversations=tuple(
                    _conversation_record(conversation)
                    for conversation in sorted(
                        project.conversations,
                        key=lambda item: (item.created_at, str(item.id)),
                    )
                ),
                workflow_runs=tuple(
                    _workflow_run_record(session, workflow_run, bases)
                    for workflow_run in sorted(
                        project.workflow_runs,
                        key=lambda item: (item.updated_at, str(item.id)),
                        reverse=True,
                    )
                ),
                artifacts=tuple(
                    _artifact_record(artifact)
                    for artifact in sorted(
                        project.artifacts,
                        key=lambda item: (
                            item.artifact_type != "story_blueprint",
                            item.title.casefold(),
                            str(item.id),
                        ),
                    )
                ),
            )

    def get_artifact_version(
        self,
        artifact_version_id: UUID,
    ) -> ArtifactVersionDetailRecord:
        """Load full immutable content, lineage, provenance, and evaluations."""
        with self._session_factory() as session:
            version = session.scalar(
                select(ArtifactVersion)
                .where(ArtifactVersion.id == artifact_version_id)
                .options(
                    joinedload(ArtifactVersion.created_by_invocation),
                    joinedload(ArtifactVersion.artifact)
                    .selectinload(Artifact.versions)
                    .joinedload(ArtifactVersion.created_by_invocation),
                    selectinload(ArtifactVersion.evaluations),
                )
            )
            if version is None:
                raise WorkspaceArtifactVersionNotFoundError(str(artifact_version_id))
            previous_logline = None
            event = (
                edit_event(session, version.id)
                if version.parent_version_id and not version.created_by_invocation_id
                else None
            )
            if event and event.event_type == LOGLINE_EDIT and version.parent_version is not None:
                previous_logline = version.parent_version.content.get("logline")
            return ArtifactVersionDetailRecord(
                artifact=_artifact_record(version.artifact),
                selected_version=_version_summary(version),
                content=dict(version.content),
                content_sha256=version.content_sha256,
                previous_logline=previous_logline,
                can_continue_blueprint=saved_blueprint_review(session, version) is not None,
                planning_sources={
                    key: src.id for key, src in planning_sources(session, version).items()
                }
                if version.artifact.artifact_type == "story_blueprint"
                else None,
                producer_field=event.payload.get("target", {}).get("field") if event else None,
                evaluations=tuple(
                    _evaluation_record(evaluation)
                    for evaluation in sorted(
                        version.evaluations,
                        key=lambda item: (item.created_at, str(item.id)),
                        reverse=True,
                    )
                ),
            )


def _project_summary(project: Project) -> ProjectSummaryRecord:
    latest_run = max(
        project.workflow_runs,
        key=lambda item: (item.updated_at, str(item.id)),
        default=None,
    )
    return ProjectSummaryRecord(
        id=project.id,
        name=project.name,
        description=project.description,
        story_format=project.story_format,
        status=project.status.value,
        updated_at=_as_utc(project.updated_at),
        conversation_count=len(project.conversations),
        artifact_count=len(project.artifacts),
        latest_workflow_run_id=latest_run.id if latest_run is not None else None,
        latest_workflow_name=(latest_run.workflow_name if latest_run is not None else None),
        latest_workflow_node=(latest_run.current_node if latest_run is not None else None),
        latest_workflow_status=(latest_run.status.value if latest_run is not None else None),
    )


def _request_summary(project: Project) -> str | None:
    # The initial brief interprets the user's request before any blueprint revisions.
    for artifact in project.artifacts:
        if artifact.artifact_type == "creative_brief" and artifact.versions:
            interpretation = artifact.versions[0].content.get("interpretation")
            if isinstance(interpretation, str) and interpretation.strip():
                summary = " ".join(interpretation.split())
                if len(summary) <= 240:
                    return summary
                # Older briefs can span several sentences. Prefer a complete thought.
                prefix = summary[:240]
                sentences = re.split(r"(?<=[.!?])\s+", prefix)
                if len(sentences) > 1:
                    return " ".join(sentences[:-1])
                return (prefix.rpartition(" ")[0] or prefix[:239]) + "…"
    return None


def _conversation_record(conversation: Conversation) -> ConversationRecord:
    return ConversationRecord(
        id=conversation.id,
        title=conversation.title,
        status=conversation.status.value,
        messages=tuple(
            MessageRecord(
                id=message.id,
                workflow_run_id=message.workflow_run_id,
                sequence_number=message.sequence_number,
                role=message.role.value,
                content=message.content,
                attachment_name=message.attributes.get("attachment_name"),
                created_at=_as_utc(message.created_at),
            )
            for message in sorted(
                conversation.messages,
                key=lambda item: item.sequence_number,
            )
        ),
    )


def _workflow_run_record(
    session: Session, workflow_run: WorkflowRun, bases: dict[UUID, ArtifactVersion]
) -> WorkflowRunRecord:
    review = (
        current_review(workflow_run.events)
        if workflow_run.pause_reason is RunPauseReason.HUMAN_APPROVAL
        else None
    )
    warnings = []
    if (
        review
        and review.version_id
        and (version := session.get(ArtifactVersion, review.version_id))
    ):
        branch = workflow_run.input_state.get("draft_branch", {})
        source_key = UUID(branch["source_blueprint_version_id"]) if branch else version.id
        if source_key not in bases:
            bases[source_key] = planning_basis(session, version, branch)
        base = bases[source_key]
        warnings = review_warnings(base.content, version.content)
        if (keep := branch.get("preserve")) and (scenes := version.content.get("scene_plans")):
            source_id = branch.get("source_scenes", {}).get(scenes[0]["id"])
            if (
                source_id
                and (source := session.get(ArtifactVersion, UUID(source_id)))
                and source.artifact.project_id == workflow_run.project_id
                and (
                    warning := opening_warning(
                        version.content, keep, source.content.get("prose", "")
                    )
                )
            ):
                warnings.insert(0, warning)
    manifest = next(
        (
            e.payload
            for e in reversed(workflow_run.events)
            if e.event_type == "workflow.production.completed"
        ),
        {},
    )
    return WorkflowRunRecord(
        id=workflow_run.id,
        parent_workflow_run_id=workflow_run.parent_workflow_run_id,
        workflow_name=workflow_run.workflow_name,
        graph_version=workflow_run.graph_version,
        status=workflow_run.status.value,
        pause_reason=(
            workflow_run.pause_reason.value if workflow_run.pause_reason is not None else None
        ),
        current_node=workflow_run.current_node,
        active_interrupt_id=review.interrupt_id if review else None,
        review_blueprint_version_id=review.version_id if review else None,
        review_warnings=warnings,
        branch_source_draft_id=UUID(branch["source_run_id"])
        if (branch := workflow_run.input_state.get("draft_branch"))
        else None,
        approved_blueprint_version_id=workflow_run.input_state.get("approved_blueprint_version_id")
        if workflow_run.workflow_name == SCENE_PRODUCTION_WORKFLOW_NAME
        else None,
        accepted_scene_version_ids=tuple(manifest.get("accepted_scene_version_ids", ())),
        final_story_bible_version_id=UUID(bible)
        if (bible := manifest.get("final_story_bible_version_id"))
        else None,
        started_at=_as_utc(workflow_run.started_at),
        completed_at=_as_utc(workflow_run.completed_at),
        updated_at=_as_utc(workflow_run.updated_at),
        error_code=workflow_run.error_code,
        error_message=workflow_run.error_message,
        failure_detail=_workflow_failure_detail(workflow_run),
        budget=RunBudget.from_data(
            workflow_run.budget,
            default_max_graph_steps=DEFAULT_MAX_GRAPH_STEPS,
        ).to_data(),
        usage=run_usage(workflow_run).to_data(),
        retryable_nodes=_retryable_nodes(workflow_run),
    )


def _workflow_failure_detail(workflow_run: WorkflowRun) -> str | None:
    """Prefer the last safe specialist diagnostic over a generic run failure."""
    workflow_detail = (
        workflow_run.error_message.strip()
        if isinstance(workflow_run.error_message, str) and workflow_run.error_message.strip()
        else None
    )
    if workflow_run.status is not RunStatus.FAILED:
        return None
    generic_workflow_details = {
        "production specialist returned invalid structured output",
        "The persisted agentic scene-production run failed.",
    }
    if workflow_detail is not None and workflow_detail not in generic_workflow_details:
        return workflow_detail
    failed_invocations = (
        invocation
        for invocation in workflow_run.invocations
        if invocation.status is InvocationStatus.FAILED
        and isinstance(invocation.error_message, str)
        and invocation.error_message.strip()
    )
    latest_failed_invocation = max(
        failed_invocations,
        key=lambda invocation: (invocation.started_at, str(invocation.id)),
        default=None,
    )
    if latest_failed_invocation is None:
        return workflow_detail
    invocation_detail = latest_failed_invocation.error_message
    return invocation_detail.strip() if isinstance(invocation_detail, str) else workflow_detail


def _retryable_nodes(workflow_run: WorkflowRun) -> tuple[str, ...]:
    if workflow_run.workflow_name == STORY_BLUEPRINT_WORKFLOW_NAME:
        return tuple(node.value for node in BLUEPRINT_RETRYABLE_NODES)
    current_node = workflow_run.current_node
    if (
        workflow_run.workflow_name == SCENE_PRODUCTION_WORKFLOW_NAME
        and workflow_run.graph_version == SCENE_PRODUCTION_GRAPH_VERSION
        and workflow_run.status is RunStatus.FAILED
        and workflow_run.checkpoint_id
        and isinstance(current_node, str)
        and current_node in {node.value for node in ProductionNode}
    ):
        return (current_node,)
    return ()


def _artifact_record(artifact: Artifact) -> ArtifactRecord:
    versions = tuple(
        _version_summary(version)
        for version in sorted(
            artifact.versions,
            key=lambda item: item.version_number,
            reverse=True,
        )
    )
    return ArtifactRecord(
        id=artifact.id,
        artifact_key=artifact.artifact_key,
        artifact_type=artifact.artifact_type,
        title=artifact.title,
        status=artifact.status.value,
        active_version_id=versions[0].id if versions else None,
        versions=versions,
    )


def _version_summary(version: ArtifactVersion) -> ArtifactVersionSummaryRecord:
    invocation = version.created_by_invocation
    return ArtifactVersionSummaryRecord(
        id=version.id,
        version_number=version.version_number,
        parent_version_id=version.parent_version_id,
        schema_version=version.schema_version,
        change_summary=version.change_summary,
        created_at=_as_utc(version.created_at),
        specialist_role=invocation.specialist_role if invocation is not None else None,
        provider=invocation.provider if invocation is not None else None,
        model_identifier=invocation.model_identifier if invocation is not None else None,
    )


def _evaluation_record(evaluation: Evaluation) -> EvaluationRecord:
    return EvaluationRecord(
        id=evaluation.id,
        rubric_name=evaluation.rubric_name,
        rubric_version=evaluation.rubric_version,
        scores=dict(evaluation.scores),
        weighted_score=evaluation.weighted_score,
        summary=evaluation.summary,
        created_at=_as_utc(evaluation.created_at),
    )


def _require_matching_intake(
    workflow_run: WorkflowRun,
    *,
    premise: str,
    title: str,
    attachment_sha256: str | None,
) -> None:
    conversation = workflow_run.conversation
    messages = conversation.messages if conversation is not None else []
    initial_message = next(
        (message for message in messages if message.sequence_number == 1),
        None,
    )
    if (
        workflow_run.workflow_name != STORY_BLUEPRINT_WORKFLOW_NAME
        or initial_message is None
        or initial_message.role is not MessageRole.USER
        or initial_message.content != premise
        or initial_message.attributes.get("attachment_sha256") != attachment_sha256
        or workflow_run.project.name != title
    ):
        raise WorkspaceRequestConflictError(
            "request_id is already associated with a different story"
        )


def _working_title(premise: str) -> str:
    first_line = premise.splitlines()[0].strip()
    words = first_line.split()
    title = " ".join(words[:8]).rstrip(".,;:!?-—")
    return title[:200] or "Untitled story"


@overload
def _as_utc(value: datetime) -> datetime: ...


@overload
def _as_utc(value: None) -> None: ...


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)
