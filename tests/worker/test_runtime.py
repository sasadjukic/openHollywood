"""Browser-runtime integration through the durable local worker."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable
from pathlib import Path
from threading import Event
from typing import Any
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from open_hollywood_api.app import create_app
from open_hollywood_api.persistence.database import create_session_factory
from open_hollywood_api.persistence.models import (
    AgentInvocation,
    Artifact,
    ArtifactVersion,
    InvocationStatus,
    RunStatus,
    WorkflowRun,
)
from open_hollywood_api.services.blueprint_model_executor import (
    ProfileRoutedBlueprintNodeExecutor,
)
from open_hollywood_api.services.blueprint_workflow import BlueprintWorkflowService
from open_hollywood_api.services.model_profiles import (
    BUILTIN_PROFILE_IDS,
    ModelProfileStore,
)
from open_hollywood_api.services.production_model_executor import (
    ProfileRoutedProductionExecutor,
)
from open_hollywood_api.services.production_workflow import (
    SceneProductionService,
    SceneProductionWorkflowRunError,
)
from open_hollywood_api.services.workflow_commands import QueuedWorkflowCommandService
from open_hollywood_api.services.workspace import WorkspaceStore
from open_hollywood_api.story_intake import StoryAttachment
from open_hollywood_engine.artifacts import ArtifactKind
from open_hollywood_engine.evaluations import load_benchmark_corpus
from open_hollywood_engine.models import (
    ModelDeployment,
    ModelProfileMode,
    ModelRequest,
    ModelResponse,
    ModelSelection,
)
from open_hollywood_engine.workflows import (
    SCENE_PRODUCTION_WORKFLOW_NAME,
    BlueprintDecisionAction,
    BlueprintHumanDecision,
    RunBudget,
    RunControlAction,
    RunControlCommand,
    RunControlStatus,
)
from open_hollywood_worker.app import create_worker_app
from open_hollywood_worker.runtime import (
    INTERACTIVE_EXECUTION_KIND,
    WorkflowWorker,
)
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from tests.evaluations.test_agentic_blueprint import CORPUS_PATH
from tests.evaluations.test_agentic_production import ProductionFixtureGateway

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.parametrize(
    "scenario", ["premise", "attachment", "composer_after_edit", "evaluation_retry"]
)
async def test_worker_claims_browser_story_and_completes_production(
    migrated_database_path: Path,
    database_engine: Engine,
    scenario: str,
) -> None:
    file_only = scenario == "attachment"
    edit_logline = scenario != "premise"
    retry_node = "evaluation" if scenario == "evaluation_retry" else "integration"
    session_factory = create_session_factory(database_engine)
    premise = "A courier pigeon discovers that the city's drones are exchanging secrets."
    attachment = None
    if file_only:
        attachment = StoryAttachment(filename="Pigeon Express.md", content=(premise + "\n") * 180)
        premise = "Develop a short story from the attached story reference."
    prompt = load_benchmark_corpus(CORPUS_PATH).prompts[0]
    gateway = ProductionFixtureGateway(premise, prompt)
    profile_store = ModelProfileStore(session_factory)
    profile_store.list_profiles()
    local_profile_id = BUILTIN_PROFILE_IDS[ModelProfileMode.LOCAL]
    profile_store.configure_profile(
        local_profile_id,
        local_model=ModelSelection(
            provider="ollama",
            model_identifier="fixture-local",
            deployment=ModelDeployment.LOCAL,
        ),
        cloud_model=None,
    )
    profile_store.activate_profile(local_profile_id)
    created = WorkspaceStore(session_factory).create_story_project(
        request_id=uuid4(),
        premise="" if file_only else premise,
        title="Pigeon Express",
        attachment=attachment,
    )
    blueprint_executor = ProfileRoutedBlueprintNodeExecutor(
        session_factory=session_factory,
        gateway=gateway,
    )
    production_executor = ProfileRoutedProductionExecutor(
        session_factory=session_factory,
        gateway=gateway,
    )

    async with (
        BlueprintWorkflowService(
            migrated_database_path,
            session_factory,
            blueprint_executor,
        ) as blueprint_service,
        SceneProductionService(
            database_path=migrated_database_path,
            session_factory=session_factory,
            executor=production_executor,
        ) as production_service,
    ):
        worker = WorkflowWorker(
            session_factory=session_factory,
            blueprint_service=blueprint_service,
            production_service=production_service,
            poll_interval_seconds=0.01,
        )
        await worker.start()
        try:
            await _wait_for(
                lambda: _run_status(session_factory, created.workflow_run_id) is RunStatus.PAUSED
            )
            with session_factory.begin() as session:
                legacy_run = session.get(WorkflowRun, created.workflow_run_id)
                assert legacy_run is not None
                if attachment:
                    version_id = UUID(legacy_run.input_state["story_reference_version_id"])
                    for request in gateway.requests:
                        if request.invocation.specialist_role in {
                            "brief_architect",
                            "premise_architect",
                            "world_builder",
                            "character_architect",
                        }:
                            assert version_id in request.invocation.input_artifact_version_ids
                            inputs = json.loads(request.messages[-1].content)["input_artifacts"]
                            assert any(
                                item["content"] == attachment.model_dump() for item in inputs
                            )
                        else:
                            assert version_id not in request.invocation.input_artifact_version_ids
                    assert (
                        WorkspaceStore(session_factory)
                        .get_project_workspace(created.project_id)
                        .request_summary
                    )
                constraints = legacy_run.input_state["benchmark_constraints"]
                assert "category" not in constraints
                # Retry a saved pre-v10 interactive run through the ordinary planning gateway.
                legacy_run.input_state = {
                    **legacy_run.input_state,
                    "benchmark_constraints": {**constraints, "category": "interactive"},
                }
                legacy_run.budget = RunBudget().to_data()
            initial_integrations = sum(
                request.invocation.specialist_role == "blueprint_integrator"
                for request in gateway.requests
            )
            retry = await QueuedWorkflowCommandService(
                session_factory,
                blueprint_service,
                production_service,
                wake_worker=worker.wake,
            ).apply_control(
                created.workflow_run_id,
                RunControlCommand(
                    id=uuid4(),
                    action=RunControlAction.RETRY_FROM_NODE,
                    target_node=retry_node,
                ),
            )
            assert retry.command_status is RunControlStatus.PENDING
            assert retry.resulting_workflow_run_id is not None
            active_blueprint_run_id = retry.resulting_workflow_run_id
            await _wait_for(
                lambda: _run_status(session_factory, active_blueprint_run_id) is RunStatus.PAUSED
            )
            assert sum(
                request.invocation.specialist_role == "blueprint_integrator"
                for request in gateway.requests
            ) == initial_integrations + int(retry_node == "integration")
            retry_payload = json.loads(gateway.requests[-1].messages[-1].content)
            assert retry_payload["frozen_user_premise"] == premise
            assert retry_payload["frozen_benchmark_constraints"] == constraints
            blueprint = await blueprint_service.inspect(active_blueprint_run_id)
            assert blueprint.awaiting_approval is True
            assert blueprint.interrupt_id is not None
            if edit_logline:
                original = next(
                    ref for ref in blueprint.artifacts if ref.kind is ArtifactKind.STORY_BLUEPRINT
                )
                request_count = len(gateway.requests)
                edited_id = await _edit_review_logline(
                    blueprint_service,
                    session_factory,
                    created.project_id,
                    active_blueprint_run_id,
                    blueprint.interrupt_id,
                    original.version_id,
                )
                blueprint = await blueprint_service.inspect(active_blueprint_run_id)
                assert blueprint.interrupt_id == str(edited_id)
                assert len(gateway.requests) == request_count
                if scenario == "composer_after_edit":
                    blueprint = await blueprint_service.resume(
                        active_blueprint_run_id,
                        BlueprintHumanDecision(
                            id=uuid4(),
                            interrupt_id=str(edited_id),
                            action=BlueprintDecisionAction.REVISE,
                            instruction="Clarify the setting while keeping the logline.",
                        ),
                    )
                    assert edited_id in gateway.requests[-2].invocation.input_artifact_version_ids
                    edited_id = next(
                        ref.version_id
                        for ref in blueprint.artifacts
                        if ref.kind is ArtifactKind.STORY_BLUEPRINT
                    )
            assert blueprint.interrupt_id is not None
            await blueprint_service.resume(
                active_blueprint_run_id,
                BlueprintHumanDecision(
                    id=uuid4(),
                    interrupt_id=blueprint.interrupt_id,
                    action=BlueprintDecisionAction.APPROVE,
                ),
            )
            await _wait_for(
                lambda: (
                    _production_status(session_factory, active_blueprint_run_id)
                    is RunStatus.SUCCEEDED
                )
            )
            if edit_logline:
                with pytest.raises(SceneProductionWorkflowRunError, match="lineage"):
                    await production_service.prepare(active_blueprint_run_id, original)
        finally:
            await worker.stop()

    with session_factory() as session:
        source_run = session.get(WorkflowRun, created.workflow_run_id)
        assert source_run is not None
        assert source_run.status is RunStatus.CANCELLED
        assert source_run.budget["per_call_output_tokens"] == 2_000
        blueprint_run = session.get(WorkflowRun, active_blueprint_run_id)
        assert blueprint_run is not None
        assert blueprint_run.status is RunStatus.SUCCEEDED
        assert blueprint_run.pause_reason is None
        assert blueprint_run.input_state["execution_kind"] == INTERACTIVE_EXECUTION_KIND
        assert blueprint_run.input_state["model_profile_id"] == str(local_profile_id)
        assert blueprint_run.budget["per_call_input_tokens"] == 12_000
        assert blueprint_run.budget["per_call_output_tokens"] == 8_000
        production_run = session.scalar(
            select(WorkflowRun).where(
                WorkflowRun.parent_workflow_run_id == active_blueprint_run_id,
                WorkflowRun.workflow_name == SCENE_PRODUCTION_WORKFLOW_NAME,
            )
        )
        assert production_run is not None
        assert production_run.status is RunStatus.SUCCEEDED
        if edit_logline:
            assert production_run.input_state["approved_blueprint_version_id"] == str(edited_id)
            assert any(
                request.invocation.specialist_role == "scene_writer"
                and edited_id in request.invocation.input_artifact_version_ids
                and "A courier pigeon must choose whose secret to carry."
                in request.messages[-1].content
                for request in gateway.requests[request_count:]
            )
        invocation_count = session.scalar(select(func.count(AgentInvocation.id)))
        scene_count = session.scalar(
            select(func.count(Artifact.id)).where(
                Artifact.artifact_type == ArtifactKind.SCENE_DRAFT.value
            )
        )
        assert invocation_count is not None and invocation_count > 0
        assert scene_count is not None and scene_count >= 3


async def _edit_review_logline(
    service: BlueprintWorkflowService,
    sessions: sessionmaker[Session],
    project_id: UUID,
    run_id: UUID,
    interrupt_id: str,
    parent_id: UUID,
) -> UUID:
    workspace = WorkspaceStore(sessions)
    parent = workspace.get_artifact_version(parent_id)
    app = create_app(blueprint_workflow_service=service, workspace_store=workspace)
    path = f"/api/v1/workflow-runs/{run_id}"
    body = {
        "interrupt_id": interrupt_id,
        "parent_version_id": str(parent_id),
        "logline": "A courier pigeon learns a secret.",
    }
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        first, duplicate = await asyncio.gather(
            client.put(f"{path}/blueprint/logline", json=body),
            client.put(f"{path}/blueprint/logline", json=body),
        )
        assert first.status_code == duplicate.status_code == 200
        assert first.json() == duplicate.json()
        stale = await client.put(f"{path}/blueprint/logline", json={**body, "logline": "Old tab."})
        assert stale.status_code == 409
        old_approval = await client.post(
            f"{path}/decisions",
            json={
                "action": "approve",
                "decision_id": str(uuid4()),
                "interrupt_id": interrupt_id,
            },
        )
        assert old_approval.status_code == 409
        edit = (await client.get(f"/api/v1/artifact-versions/{first.json()}")).json()
        assert edit["content"] == {**parent.content, "logline": body["logline"]}
        assert edit["previous_logline"] == parent.content["logline"]
        assert edit["selected_version"]["parent_version_id"] == str(parent_id)
        assert edit["selected_version"]["model_identifier"] is None
        assert workspace.get_artifact_version(parent_id).content == parent.content
        reloaded = (await client.get(f"/api/v1/projects/{project_id}/workspace")).json()
        run = next(r for r in reloaded["workflow_runs"] if r["id"] == str(run_id))
        assert run["review_blueprint_version_id"] == first.json()
        assert run["active_interrupt_id"] == first.json()
        assert run["status"] == "paused"
        second = await client.put(
            f"{path}/blueprint/logline",
            json={
                "interrupt_id": run["active_interrupt_id"],
                "parent_version_id": first.json(),
                "logline": "A courier pigeon must choose whose secret to carry.",
            },
        )
        assert second.status_code == 200
        assert (
            workspace.get_artifact_version(UUID(second.json())).previous_logline == body["logline"]
        )
        return UUID(second.json())


@pytest.mark.parametrize("operator_stop", [False, True])
@pytest.mark.parametrize("delayed_cleanup", [False, True])
async def test_worker_cancels_active_call_and_restarts_only_unfinished_work(
    operator_stop: bool,
    delayed_cleanup: bool,
    migrated_database_path: Path,
    database_engine: Engine,
) -> None:
    sessions = create_session_factory(database_engine)
    prompt = load_benchmark_corpus(CORPUS_PATH).prompts[0]
    started = asyncio.Event()
    cleanup_started = asyncio.Event()
    release_cleanup = Event()
    provider_tasks: list[asyncio.Task[Any]] = []
    loop = asyncio.get_running_loop()

    class ControlledExecutor(ProfileRoutedBlueprintNodeExecutor):
        def _fail_invocation(self, *args: Any, **kwargs: Any) -> None:
            if delayed_cleanup and kwargs.get("code") == "cancelled_execution":
                loop.call_soon_threadsafe(cleanup_started.set)
                if not release_cleanup.wait(timeout=5):
                    raise TimeoutError("test did not release invocation cleanup")
            super()._fail_invocation(*args, **kwargs)

    class BlockingGateway(ProductionFixtureGateway):
        async def generate(self, request: ModelRequest) -> ModelResponse:
            if request.invocation.specialist_role == "premise_architect" and not started.is_set():
                task = asyncio.current_task()
                assert task is not None
                provider_tasks.append(task)
                started.set()
                await asyncio.Event().wait()
            return await super().generate(request)

    gateway = BlockingGateway(prompt.prompt, prompt)
    profiles = ModelProfileStore(sessions)
    profile_id = BUILTIN_PROFILE_IDS[ModelProfileMode.CLOUD]
    profiles.configure_profile(
        profile_id,
        local_model=None,
        cloud_model=ModelSelection(
            provider="ollama", model_identifier="cloud-fixture", deployment=ModelDeployment.CLOUD
        ),
    )
    profiles.activate_profile(profile_id)
    workspace = WorkspaceStore(sessions)
    created = workspace.create_story_project(request_id=uuid4(), premise=prompt.prompt, title=None)
    async with (
        BlueprintWorkflowService(
            migrated_database_path,
            sessions,
            ControlledExecutor(session_factory=sessions, gateway=gateway),
        ) as blueprint,
        SceneProductionService(
            database_path=migrated_database_path,
            session_factory=sessions,
            executor=ProfileRoutedProductionExecutor(session_factory=sessions, gateway=gateway),
        ) as production,
    ):
        worker = WorkflowWorker(
            session_factory=sessions,
            blueprint_service=blueprint,
            production_service=production,
            poll_interval_seconds=0.01,
        )
        await worker.start()
        try:
            await asyncio.wait_for(started.wait(), timeout=10)
            with sessions() as session:
                original = {
                    v.id: v.content_sha256 for v in session.scalars(select(ArtifactVersion))
                }
                active = session.scalar(
                    select(AgentInvocation).where(
                        AgentInvocation.status == InvocationStatus.RUNNING
                    )
                )
                assert active is not None
                active_id = active.id
            if operator_stop:
                commands = QueuedWorkflowCommandService(
                    sessions,
                    blueprint,
                    production,
                    wake_worker=worker.wake,
                    cancel_active_run=worker.cancel_active_run,
                )
                command = RunControlCommand(id=uuid4(), action=RunControlAction.STOP)
                await commands.apply_control(created.workflow_run_id, command)
                await commands.apply_control(created.workflow_run_id, command)
        finally:
            stopping = asyncio.create_task(worker.stop())
            try:
                if delayed_cleanup:
                    await asyncio.wait_for(cleanup_started.wait(), timeout=5)
                    provider_tasks[0].cancel()  # Repeated graph cancellation during persistence.
                    with pytest.raises(TimeoutError):
                        await asyncio.wait_for(asyncio.shield(stopping), timeout=0.05)
            finally:
                release_cleanup.set()
                await asyncio.wait_for(stopping, timeout=5)
        with sessions() as session:
            active = session.get(AgentInvocation, active_id)
            assert active and active.status is not InvocationStatus.RUNNING
            assert not active.output_versions
            assert active.completed_at is not None

        # A fresh claimant must recover shutdown work but respect a durable user stop.
        restarted = WorkflowWorker(
            session_factory=sessions,
            blueprint_service=blueprint,
            production_service=production,
            poll_interval_seconds=0.01,
        )
        sibling = workspace.create_story_project(
            request_id=uuid4(), premise=prompt.prompt, title=None
        )
        await restarted.start()
        try:
            await _wait_for(
                lambda: _run_status(sessions, sibling.workflow_run_id) is RunStatus.PAUSED,
                timeout_seconds=15,
            )
            assert _run_status(sessions, created.workflow_run_id) is (
                RunStatus.CANCELLED if operator_stop else RunStatus.PAUSED
            )
            with sessions() as session:
                assert (
                    original.items()
                    <= {
                        v.id: v.content_sha256 for v in session.scalars(select(ArtifactVersion))
                    }.items()
                )
                source = session.get(WorkflowRun, created.workflow_run_id)
                assert source is not None
                assert not source.child_workflow_runs  # No drafting before approval.
                assert len(source.control_commands) == (1 if operator_stop else 0)
                assert not any(i.status is InvocationStatus.RUNNING for i in source.invocations)
                assert len(source.invocations) == (2 if operator_stop else 7)
        finally:
            await restarted.stop()


async def test_worker_leaves_story_pending_until_a_complete_profile_is_active(
    migrated_database_path: Path,
    database_engine: Engine,
) -> None:
    session_factory = create_session_factory(database_engine)
    created = WorkspaceStore(session_factory).create_story_project(
        request_id=uuid4(),
        premise="A lost button keeps returning to a collector's empty display case.",
        title="The Collector of Lost Buttons",
    )
    gateway = ProductionFixtureGateway(
        "A lost button keeps returning to a collector's empty display case.",
        load_benchmark_corpus(CORPUS_PATH).prompts[0],
    )
    async with (
        BlueprintWorkflowService(
            migrated_database_path,
            session_factory,
            ProfileRoutedBlueprintNodeExecutor(
                session_factory=session_factory,
                gateway=gateway,
            ),
        ) as blueprint_service,
        SceneProductionService(
            database_path=migrated_database_path,
            session_factory=session_factory,
            executor=ProfileRoutedProductionExecutor(
                session_factory=session_factory,
                gateway=gateway,
            ),
        ) as production_service,
    ):
        worker = WorkflowWorker(
            session_factory=session_factory,
            blueprint_service=blueprint_service,
            production_service=production_service,
            poll_interval_seconds=0.01,
        )
        await worker.start()
        try:
            await _wait_for(
                lambda: _event_exists(
                    session_factory,
                    created.workflow_run_id,
                    "workflow.waiting_for_model_profile",
                )
            )
        finally:
            await worker.stop()

    with session_factory() as session:
        run = session.get(WorkflowRun, created.workflow_run_id)
        assert run is not None
        assert run.status is RunStatus.PENDING
        assert run.pause_reason is None
        assert session.scalar(select(func.count(AgentInvocation.id))) == 0


async def test_composed_app_exposes_worker_owned_run_commands(
    migrated_database_path: Path,
) -> None:
    prompt = load_benchmark_corpus(CORPUS_PATH).prompts[0]
    application = create_worker_app(
        gateway=ProductionFixtureGateway(prompt.prompt, prompt),
        poll_interval_seconds=0.01,
    )
    transport = ASGITransport(app=application)

    async with (
        application.router.lifespan_context(application),
        AsyncClient(transport=transport, base_url="http://test") as client,
    ):
        response = await client.post(
            "/api/v1/workflow-runs/00000000-0000-4000-8000-000000000000/controls",
            json={"action": "stop", "command_id": str(uuid4())},
        )

    assert migrated_database_path.is_file()
    assert response.status_code == 404
    assert response.json()["detail"] == "Workflow run not found"


async def _wait_for(predicate: Callable[[], bool], *, timeout_seconds: float = 5) -> None:
    deadline = asyncio.get_running_loop().time() + timeout_seconds
    while not predicate():
        if asyncio.get_running_loop().time() >= deadline:
            raise AssertionError("timed out waiting for durable workflow state")
        await asyncio.sleep(0.01)


def _run_status(
    session_factory: sessionmaker[Session],
    workflow_run_id: object,
) -> RunStatus:
    with session_factory() as session:
        run = session.get(WorkflowRun, workflow_run_id)
        assert run is not None
        return run.status


def _production_status(
    session_factory: sessionmaker[Session],
    blueprint_run_id: object,
) -> RunStatus | None:
    with session_factory() as session:
        run = session.scalar(
            select(WorkflowRun).where(
                WorkflowRun.parent_workflow_run_id == blueprint_run_id,
                WorkflowRun.workflow_name == SCENE_PRODUCTION_WORKFLOW_NAME,
            )
        )
        return run.status if run is not None else None


def _event_exists(
    session_factory: sessionmaker[Session],
    workflow_run_id: object,
    event_type: str,
) -> bool:
    with session_factory() as session:
        return (
            session.scalar(
                select(WorkflowRun.id)
                .join(WorkflowRun.events)
                .where(
                    WorkflowRun.id == workflow_run_id,
                    WorkflowRun.events.any(event_type=event_type),
                )
                .limit(1)
            )
            is not None
        )
