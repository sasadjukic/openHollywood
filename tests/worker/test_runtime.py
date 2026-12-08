"""Browser-runtime integration through the durable local worker."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable
from dataclasses import replace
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
from open_hollywood_api.services.blueprint_workflow import (
    BlueprintWorkflowRunError,
    BlueprintWorkflowService,
)
from open_hollywood_api.services.exports import ProjectExportStore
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
from open_hollywood_api.services.run_controls import RunControlStore
from open_hollywood_api.services.story_drafts import rewrite_context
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
    BlueprintCastChange,
    BlueprintDecisionAction,
    BlueprintFieldTarget,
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


class ProducerNotesGateway(ProductionFixtureGateway):
    """Script two independent notes on the same scene, as in the Super Picnic trial."""

    async def generate(self, request: ModelRequest) -> ModelResponse:
        response = await super().generate(request)
        role = request.invocation.specialist_role
        if role not in {"character_architect", "blueprint_integrator"}:
            return response
        payload = json.loads(request.messages[-1].content)
        change = payload["output_invariants"].get("cast_change")
        if change:
            if role == "character_architect":
                result: dict[str, Any] = {"new_relationships": []}
                if change["operation"] == "add":
                    result["character"] = {
                        **self.blueprint.characters[0].model_dump(),
                        "id": "zz_gary",
                        "name": change["character"],
                    }
                    result["new_relationships"] = [
                        {
                            **self.blueprint.relationships[0].model_dump(),
                            "id": "gary_rival",
                            "source_character_id": "zz_gary",
                            "target_character_id": self.blueprint.characters[0].id,
                        }
                    ]
            else:
                result = {"edits": []}
                if change["operation"] == "add":
                    result["edits"] = [
                        {
                            "section": section,
                            "item_id": item,
                            "field": "character_ids",
                            "value": ["zz_gary"],
                        }
                        for section, item in (
                            ("scene_plans", self.blueprint.scene_plans[0].id),
                            ("beats", self.blueprint.beats[0].id),
                        )
                    ]
            return replace(response, content=json.dumps(result))
        if "revise_field" in payload["output_invariants"]:
            return replace(
                response,
                content=json.dumps(
                    {"value": ["She missed the Sprite Olympics because her socks did not match."]}
                ),
            )
        if payload["output_schema"]["title"] != "_PlanRevision":
            return response
        baseline = next(
            item["content"]
            for item in payload["input_artifacts"]
            if item["artifact_kind"] == "story_blueprint"
        )
        scene = {"section": "scene_plans", "item_id": baseline["scene_plans"][0]["id"]}
        if "Olympics" in payload["assignment"]["human_revision_instruction"]:
            edits = [
                {
                    **scene,
                    "field": "required_elements",
                    "value": ["Reveal the mismatched socks at the Sprite Olympics."],
                }
            ]
        else:
            edits = [
                {**scene, "field": "conflict", "value": "Gary the rat races for the strawberry."},
                {**scene, "field": "required_elements", "value": ["Gary reaches the river."]},
            ]
        return replace(response, content=json.dumps({"edits": edits}))


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


class RewriteGateway(ProductionFixtureGateway):
    interrupted: bool = False

    async def generate(self, request: ModelRequest) -> ModelResponse:
        payload = json.loads(request.messages[-1].content)
        packet = payload.get("producer_rewrite")
        if packet and request.invocation.specialist_role == "scene_writer":
            if payload["assignment"]["unit_number"] == 2 and not self.interrupted:
                self.interrupted = True
                await asyncio.Event().wait()
            response = await super().generate(request)
            content = json.loads(response.content)
            content["prose"] = packet["source_scene"]["prose"]
            if packet.get("protected_wording"):
                for passage in reversed(packet["protected_wording"]):
                    start = passage["start"]
                    prose = content["prose"]
                    assert prose.startswith(passage["text"], start)
                    content["prose"] = (
                        prose[:start] + passage["marker"] + prose[start + len(passage["text"]) :]
                    )
                content["prose"] = "At first light, " + content["prose"]
            if packet["notes"]:
                content["prose"] += "\n\nThe pigeon folded the letter into a little boat."
            if (
                any("learns first" in t for t in packet.get("related_scene_notes", []))
                and payload["assignment"]["revision_number"] > 0
            ):
                content["prose"] += "\n\nOnly now did the porter understand."
            if (
                packet.get("revisited_blueprint")
                and payload["assignment"]["unit_number"] == 3
                and payload["assignment"]["revision_number"] > 0
            ):
                content["prose"] += "\n\nThe unopened letter went back across the river."
            return replace(response, content=json.dumps(content))
        if (
            packet
            and packet.get("revisited_blueprint")
            and request.invocation.specialist_role == "continuity_supervisor"
            and payload["assignment"]["unit_number"] == 3
        ):
            response = await super().generate(request)
            content = json.loads(response.content)
            target = next(
                e for e in payload["requirement_coverage_catalog"] if "unopened letter" in e["text"]
            )
            assert target["enforcement"] == "producer"
            assert payload["assignment"]["unit_id"] and packet["source_scene"]["version_id"]
            if payload["assignment"]["revision_number"] == 0:
                content["requirement_coverage"][target["id"]].update(
                    status="partial",
                    coverage_assessment="The letter appears but is not returned.",
                    recommended_resolution="Return the unopened letter in this scene.",
                )
            return replace(response, content=json.dumps(content))
        if (
            packet
            and any("learns first" in t for t in packet.get("related_scene_notes", []))
            and request.invocation.specialist_role == "continuity_supervisor"
            and payload["assignment"]["unit_number"] == 3
            and payload["assignment"]["revision_number"] == 0
        ):
            response = await super().generate(request)
            content = json.loads(response.content)
            content["requirement_coverage"]["producer_story_note_1"].update(
                status="partial",
                coverage_assessment="The porter's reaction still assumes he already knew.",
                recommended_resolution="Let the porter recognize the truth only now.",
            )
            return replace(response, content=json.dumps(content))
        return await super().generate(request)


@pytest.mark.parametrize(
    "scenario",
    [
        "premise",
        "attachment",
        "composer_after_edit",
        "evaluation_retry",
        "cast_add",
        "cast_remove",
        "rewrite",
    ],
)
async def test_worker_claims_browser_story_and_completes_production(
    migrated_database_path: Path,
    database_engine: Engine,
    scenario: str,
) -> None:
    file_only = scenario == "attachment"
    edit_logline = scenario not in {"premise", "rewrite"}
    retry_node = "evaluation" if scenario == "evaluation_retry" else "integration"
    session_factory = create_session_factory(database_engine)
    premise = "A courier pigeon discovers that the city's drones are exchanging secrets."
    attachment = None
    if file_only:
        attachment = StoryAttachment(filename="Pigeon Express.md", content=(premise + "\n") * 180)
        premise = "Develop a short story from the attached story reference."
    prompt = load_benchmark_corpus(CORPUS_PATH).prompts[0]
    gateway = (
        ProducerNotesGateway(premise, prompt)
        if scenario in {"composer_after_edit", "cast_add", "cast_remove"}
        else ProductionFixtureGateway(premise, prompt)
    )
    if scenario == "rewrite":
        gateway = RewriteGateway(premise, prompt)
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
                edited_id = await _edit_review(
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
                    saved_review = blueprint
                    saved_version_id = edited_id
                    reviewed = WorkspaceStore(session_factory).get_artifact_version(edited_id)
                    character = reviewed.content["characters"][0]
                    target = BlueprintFieldTarget(
                        artifact_key=f"character_{character['id']}", field="secrets"
                    )
                    note = BlueprintHumanDecision(
                        id=uuid4(),
                        interrupt_id=str(edited_id),
                        action=BlueprintDecisionAction.REVISE,
                        target=target,
                        instruction="Give her a Sprite Olympics secret. Reveal it in scene one.",
                    )
                    blueprint = await blueprint_service.resume(active_blueprint_run_id, note)
                    assert (
                        await blueprint_service.resume(active_blueprint_run_id, note)
                    ) == blueprint
                    assert [r.invocation.specialist_role for r in gateway.requests[-3:]] == [
                        "character_architect",
                        "blueprint_integrator",
                        "blueprint_critic",
                    ]
                    assert blueprint.interrupt_id is not None
                    edited_id = next(
                        ref.version_id
                        for ref in blueprint.artifacts
                        if ref.kind is ArtifactKind.STORY_BLUEPRINT
                    )
                    interim = WorkspaceStore(session_factory).get_artifact_version(edited_id)
                    assert interim.content["proposed_ending"] == reviewed.content["proposed_ending"]
                    pinned = (interim.planning_sources or {})[target.artifact_key]
                    dossier = WorkspaceStore(session_factory).get_artifact_version(pinned)
                    assert dossier.content == {
                        **character,
                        "secrets": [
                            "She missed the Sprite Olympics because her socks did not match."
                        ],
                    }
                    assert pinned in gateway.requests[-2].invocation.input_artifact_version_ids
                    assert "Sprite Olympics" in str(
                        interim.content["scene_plans"][0]["required_elements"]
                    )
                    blueprint = await blueprint_service.resume(
                        active_blueprint_run_id,
                        BlueprintHumanDecision(
                            id=uuid4(),
                            interrupt_id=blueprint.interrupt_id,
                            action=BlueprintDecisionAction.REVISE,
                            instruction="Make Gary the rat an obstacle at the river.",
                        ),
                    )
                    assert edited_id in gateway.requests[-2].invocation.input_artifact_version_ids
                    assert (
                        "The chipped brass fare token" in gateway.requests[-2].messages[-1].content
                    )
                    edited_id = next(
                        ref.version_id
                        for ref in blueprint.artifacts
                        if ref.kind is ArtifactKind.STORY_BLUEPRINT
                    )
            if scenario in {"cast_add", "cast_remove"}:
                store = WorkspaceStore(session_factory)
                before = store.get_artifact_version(edited_id)
                calls = len(gateway.requests)
                assert blueprint.interrupt_id
                command = BlueprintHumanDecision(
                    id=uuid4(),
                    interrupt_id=blueprint.interrupt_id,
                    action=BlueprintDecisionAction.REVISE,
                    target=BlueprintCastChange(operation="add", character="Gary"),
                    instruction="Give Gary a rivalry with the courier in scene one.",
                )
                with pytest.raises(BlueprintWorkflowRunError, match="already in the reviewed cast"):
                    await blueprint_service.resume(
                        active_blueprint_run_id,
                        replace(
                            command,
                            id=uuid4(),
                            target=BlueprintCastChange(
                                operation="add", character=before.content["characters"][0]["name"]
                            ),
                        ),
                    )
                assert len(gateway.requests) == calls
                blueprint = await blueprint_service.resume(active_blueprint_run_id, command)
                assert await blueprint_service.resume(active_blueprint_run_id, command) == blueprint
                assert blueprint.interrupt_id and blueprint.awaiting_approval
                edited_id = next(
                    ref.version_id
                    for ref in blueprint.artifacts
                    if ref.kind is ArtifactKind.STORY_BLUEPRINT
                )
                added = store.get_artifact_version(edited_id)
                assert added.content["characters"] == [
                    *before.content["characters"],
                    {
                        **gateway.blueprint.characters[0].model_dump(mode="json"),
                        "id": "zz_gary",
                        "name": "Gary",
                    },
                ]
                assert added.content["creative_brief"] == {
                    **before.content["creative_brief"],
                    "target_significant_character_count": len(before.content["characters"]) + 1,
                }
                assert "zz_gary" in added.content["scene_plans"][0]["character_ids"]
                assert "zz_gary" in added.content["beats"][0]["character_ids"]
                assert added.planning_sources and before.planning_sources
                assert all(
                    added.planning_sources[key] == value
                    for key, value in before.planning_sources.items()
                )
                if scenario == "cast_remove":
                    cast_review = blueprint
                    blueprint = await blueprint_service.resume(
                        active_blueprint_run_id,
                        replace(
                            command,
                            id=uuid4(),
                            interrupt_id=blueprint.interrupt_id,
                            target=BlueprintCastChange(operation="remove", character="zz_gary"),
                            instruction="Cut Gary and his rivalry.",
                        ),
                    )
                    assert blueprint.awaiting_approval
                    edited_id = next(
                        ref.version_id
                        for ref in blueprint.artifacts
                        if ref.kind is ArtifactKind.STORY_BLUEPRINT
                    )
                    removed = store.get_artifact_version(edited_id)
                    assert removed.content == before.content
                    assert removed.planning_sources == before.planning_sources
                    assert (
                        store.get_artifact_version(added.selected_version.id).content
                        == added.content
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
            if isinstance(gateway, RewriteGateway):
                await _exercise_manuscript_rewrites(
                    session_factory, created.project_id, gateway, worker
                )
                await _exercise_blueprint_branch(
                    session_factory, created.project_id, gateway, blueprint_service
                )
                await _exercise_scoped_rewrites(session_factory, created.project_id, gateway)
            if scenario == "cast_remove":
                calls = len(gateway.requests)
                restored_run = blueprint_service.queue_blueprint_continuation(
                    created.project_id, added.selected_version.id, uuid4()
                )
                await _wait_for(
                    lambda: _run_status(session_factory, restored_run) is RunStatus.PAUSED
                )
                restored = await blueprint_service.inspect(restored_run)
                assert restored.awaiting_approval
                assert set(restored.artifacts) == set(cast_review.artifacts)
                assert len(gateway.requests) == calls
            if scenario == "composer_after_edit":
                # Return to an earlier producer edit after both revision and production.
                calls = len(gateway.requests)
                workspace = WorkspaceStore(session_factory)
                app = create_app(
                    blueprint_workflow_service=blueprint_service, workspace_store=workspace
                )
                async with AsyncClient(
                    transport=ASGITransport(app=app), base_url="http://test"
                ) as client:
                    detail = await client.get(f"/api/v1/artifact-versions/{saved_version_id}")
                    assert detail.json()["can_continue_blueprint"]
                    path = (
                        f"/api/v1/projects/{created.project_id}/blueprint-versions/"
                        f"{saved_version_id}/continuations/{uuid4()}"
                    )
                    assert (
                        await client.put(path.replace(str(created.project_id), str(uuid4())))
                    ).status_code == 409
                    first, duplicate = await asyncio.gather(client.put(path), client.put(path))
                    assert first.status_code == duplicate.status_code == 200
                    assert first.json() == duplicate.json()
                    child = UUID(first.json())
                    reused = await client.put(path.replace(str(saved_version_id), str(edited_id)))
                    assert reused.status_code == 409
                await _wait_for(lambda: _run_status(session_factory, child) is RunStatus.PAUSED)
                reopened = await blueprint_service.inspect(child)
                assert reopened.interrupt_id and reopened.interrupt_id != saved_review.interrupt_id
                assert set(reopened.artifacts) == set(saved_review.artifacts)
                assert len(gateway.requests) == calls
                assert (
                    _production_status(session_factory, active_blueprint_run_id)
                    is RunStatus.SUCCEEDED
                )
                updated = await blueprint_service.resume(
                    child,
                    BlueprintHumanDecision(
                        id=uuid4(),
                        interrupt_id=reopened.interrupt_id,
                        action=BlueprintDecisionAction.REVISE,
                        instruction="Make Gary the rat an obstacle at the river.",
                    ),
                )
                assert updated.awaiting_approval and updated.interrupt_id
                assert updated.interrupt_id != reopened.interrupt_id
                assert (
                    saved_version_id
                    in gateway.requests[calls].invocation.input_artifact_version_ids
                )
                await blueprint_service.resume(
                    child,
                    BlueprintHumanDecision(
                        id=uuid4(),
                        interrupt_id=updated.interrupt_id,
                        action=BlueprintDecisionAction.APPROVE,
                    ),
                )
                await _wait_for(
                    lambda: _production_status(session_factory, child) is RunStatus.SUCCEEDED
                )
                history = workspace.get_project_workspace(created.project_id)
                drafts = [
                    r
                    for r in history.workflow_runs
                    if r.workflow_name == SCENE_PRODUCTION_WORKFLOW_NAME
                ]
                assert len(drafts) == 2
                assert all(r.accepted_scene_version_ids for r in drafts)
                assert set(drafts[0].accepted_scene_version_ids).isdisjoint(
                    drafts[1].accepted_scene_version_ids
                )
                earlier = next(
                    r for r in drafts if r.parent_workflow_run_id == active_blueprint_run_id
                )
                assert earlier.approved_blueprint_version_id == str(edited_id)
                exports = ProjectExportStore(session_factory)
                for draft in drafts:
                    download = exports.render(created.project_id, "markdown", draft.id)
                    assert (
                        tuple(str(ref.artifact_version_id) for ref in download.source_versions)
                        == draft.accepted_scene_version_ids
                    )
                assert (
                    exports.get_manifest(created.project_id).source_versions
                    == exports.get_manifest(created.project_id, drafts[0].id).source_versions
                )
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
            approved = session.get(ArtifactVersion, edited_id)
            assert approved is not None
            if scenario == "cast_add":
                assert added.planning_sources
                assert any(
                    req.invocation.specialist_role == "scene_writer"
                    and added.planning_sources["character_zz_gary"]
                    in req.invocation.input_artifact_version_ids
                    for req in gateway.requests
                )
            assert approved.content["characters"][0]["motivation"] == "To repay the old ferryman."
            if scenario != "composer_after_edit":
                assert approved.content["scene_plans"][0]["required_elements"] == [
                    "The chipped brass fare token"
                ]
                assert any(
                    request.invocation.specialist_role == "scene_writer"
                    and edited_id in request.invocation.input_artifact_version_ids
                    and "The chipped brass fare token" in request.messages[-1].content
                    and "To repay the old ferryman." in request.messages[-1].content
                    for request in gateway.requests[request_count:]
                )
            else:
                assert approved.content["characters"][0] == dossier.content
                scene = approved.content["scene_plans"][0]
                assert "Gary" in scene["conflict"]
                assert scene["required_elements"] == [
                    *interim.content["scene_plans"][0]["required_elements"],
                    "Gary reaches the river.",
                ]
                assert any(
                    req.invocation.specialist_role == "scene_writer"
                    and edited_id in req.invocation.input_artifact_version_ids
                    and "Reveal the mismatched socks at the Sprite Olympics."
                    in req.messages[-1].content
                    and "Gary the rat" in req.messages[-1].content
                    for req in gateway.requests[request_count:]
                )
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


async def _exercise_manuscript_rewrites(
    session_factory: sessionmaker[Session],
    project_id: UUID,
    gateway: RewriteGateway,
    worker: WorkflowWorker,
) -> None:
    store = WorkspaceStore(session_factory)
    exports = ProjectExportStore(session_factory)
    app = create_app(workspace_store=store)
    path = f"/api/v1/projects/{project_id}/drafts"
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        library = (await client.get(path)).json()
        source_id = library["current_run_id"]
        first = (await client.get(f"{path}/{source_id}")).json()
        first_export = exports.render(project_id, "markdown")
        request_path = f"{path}/{source_id}/rewrites/{uuid4()}"
        rewrite_request = {
            "notes": [{"scene_number": 2, "text": "Let the pigeon fold the letter."}],
            "preserve": "Keep the ending.",
        }
        assert (await client.put(request_path, json={"notes": []})).status_code == 422
        pref_only = {"notes": [], "preferences_only": True}
        assert (await client.put(request_path, json=pref_only)).status_code == 409
        key = uuid4()
        preferences = f"{path}/{source_id}/preferences"
        pref_url = f"{preferences}/{key}"
        value: dict[str, Any] = {
            "text": "Keep the dialogue spare.",
            "exception": {
                "scene_id": first["scenes"][1]["scene_id"],
                "instead": "Let the greeting linger.",
            },
            "example": {
                "kind": "avoid",
                "wording": "In conclusion, I agree.",
                "reason": "Sounds like a speech.",
            },
        }
        change = {"expected_version": 0, "value": value}
        calls_before = len(gateway.requests)
        scoped = {**rewrite_request, "scope": {"impact": "wording"}}
        stale = (await client.post(f"{path}/{source_id}/rewrite-scope", json=scoped)).json()
        saved = await client.put(pref_url, json=change)
        assert saved.status_code == 200, saved.text
        assert (
            await client.put(request_path, json={**scoped, "preview_key": stale["key"]})
        ).status_code == 409
        assert (await client.put(pref_url, json=change)).json() == saved.json()
        assert (await client.get(preferences)).json() == [saved.json()]
        assert (
            await client.put(pref_url, json={**change, "value": {**value, "text": "Other."}})
        ).status_code == 409
        assert (
            await client.get(preferences.replace(str(project_id), str(uuid4())))
        ).status_code == 409
        assert len(gateway.requests) == calls_before
        assert (
            await client.put(
                request_path, json={"notes": [{"scene_number": 8, "text": "Change it"}]}
            )
        ).status_code == 409
        assert (
            await client.get(path.replace(str(project_id), str(uuid4())) + f"/{source_id}")
        ).status_code == 409
        one, two = await asyncio.gather(
            client.put(request_path, json=rewrite_request),
            client.put(request_path, json=rewrite_request),
        )
        assert one.status_code == two.status_code == 200 and one.json() == two.json()
        candidate_id = UUID(one.json())
        assert (
            await client.put(request_path, json={"notes": [{"text": "A different request."}]})
        ).status_code == 409
        await _wait_for(lambda: gateway.interrupted, timeout_seconds=20)
        await worker.stop()
        revised = {**value, "exception": {"scene_id": first["scenes"][1]["scene_id"]}}
        amended = await client.put(pref_url, json={"expected_version": 1, "value": revised})
        assert amended.status_code == 200 and amended.json()["version"] == 2
        assert exports.render(project_id, "markdown").content == first_export.content
        await worker.start()
        await _wait_for(
            lambda: _run_status(session_factory, candidate_id) is RunStatus.SUCCEEDED,
            timeout_seconds=25,
        )
        candidate = (await client.get(f"{path}/{candidate_id}")).json()
        assert candidate["blueprint_version_id"] == first["blueprint_version_id"]
        assert (await client.get(f"{path}/{source_id}")).json() == first
        assert (await client.get(path)).json()["current_run_id"] == source_id
        compare = (await client.get(f"{path}/{candidate_id}/comparison/{source_id}")).json()
        assert [i for i, row in enumerate(compare, 1) if row["changed"]] == [2]
        assert candidate["scenes"][1]["prose"].endswith("a little boat.")
        for r in gateway.requests:
            payload = json.loads(r.messages[-1].content)
            if r.invocation.specialist_role != "scene_writer" or "producer_rewrite" not in payload:
                continue
            number = payload["assignment"]["unit_number"]
            packet = payload["producer_rewrite"]
            assert packet["preserve"] == rewrite_request["preserve"]
            (pref,) = packet["creative_preferences"]
            assert pref["version"] == 1 and pref["id"] == str(key)
            assert pref["text"] == (value["exception"]["instead"] if number == 2 else value["text"])
            assert ("example" in pref) == (number != 2)
            assert "take precedence" in r.messages[0].content
            assert packet["notes"] == (["Let the pigeon fold the letter."] if number == 2 else [])
            assert (
                UUID(first["scenes"][number - 1]["version_id"])
                in r.invocation.input_artifact_version_ids
            )
        assert (await client.put(f"{path}/{candidate_id}/selection")).status_code == 200
        assert exports.render(project_id, "markdown").content != first_export.content
        assert (
            exports.render(project_id, "markdown", UUID(source_id)).content == first_export.content
        )
        assert (await client.put(f"{path}/{source_id}/selection")).status_code == 200
        assert exports.render(project_id, "markdown").content == first_export.content
        third_start = len(gateway.requests)
        third = await client.put(
            f"{path}/{candidate_id}/rewrites/{uuid4()}",
            json=pref_only,
        )
        assert third.status_code == 200
        third_id = UUID(third.json())
        retired = await client.put(
            pref_url, json={"expected_version": 2, "value": {**revised, "retired": True}}
        )
        assert retired.status_code == 200 and retired.json()["version"] == 3
        await _wait_for(
            lambda: _run_status(session_factory, third_id) is RunStatus.SUCCEEDED,
            timeout_seconds=25,
        )
        rounds = (await client.get(path)).json()
        assert rounds["current_run_id"] == source_id
        assert rounds["drafts"][-1]["source_run_id"] == str(candidate_id)
        assert candidate["applied_preferences"] == [saved.json()]
        assert (await client.get(f"{path}/{third_id}")).json()["applied_preferences"] == [
            amended.json()
        ]
        assert (
            await client.put(f"{path}/{source_id}/rewrites/{uuid4()}", json=pref_only)
        ).status_code == 409
        for r in gateway.requests[third_start:]:
            if r.invocation.specialist_role == "scene_writer":
                payload = json.loads(r.messages[-1].content)
                packet = payload["producer_rewrite"]
                if payload["assignment"]["unit_number"] == 2:
                    assert "creative_preferences" not in packet
                else:
                    assert packet["creative_preferences"][0]["version"] == 2
        with session_factory() as session:
            third_run = session.get(WorkflowRun, third_id)
            assert third_run is not None
            assert third_run.input_state["producer_rewrite"]["source_scenes"] == {
                s["scene_id"]: s["version_id"] for s in candidate["scenes"]
            }
        assert (await client.get(f"{path}/{candidate_id}")).json() == candidate
        await worker.stop()
        cancelled = await client.put(f"{path}/{source_id}/rewrites/{uuid4()}", json=rewrite_request)
        assert cancelled.status_code == 200
        cancelled_id = UUID(cancelled.json())
        RunControlStore(session_factory).stop(
            cancelled_id, RunControlCommand(id=uuid4(), action=RunControlAction.STOP)
        )
        assert _run_status(session_factory, cancelled_id) is RunStatus.CANCELLED
        assert (await client.get(path)).json() == rounds
        await _exercise_passages(session_factory, project_id, client, gateway, worker)


async def _exercise_blueprint_branch(
    sessions: sessionmaker[Session],
    project_id: UUID,
    gateway: RewriteGateway,
    blueprint: BlueprintWorkflowService,
) -> None:
    store = WorkspaceStore(sessions)
    exports = ProjectExportStore(sessions)
    library = store.drafts.library(project_id)
    source_id = library.drafts[-1].run_id
    assert source_id != library.current_run_id
    source = store.drafts.read(project_id, source_id)
    assert source.can_revisit_blueprint
    old_export = exports.render(project_id, "markdown", source_id).content
    default_export = exports.render(project_id, "markdown").content
    path = f"/api/v1/projects/{project_id}/drafts/{source_id}/blueprint-branches/{uuid4()}"
    app = create_app(workspace_store=store, blueprint_workflow_service=blueprint)
    keep = "Keep the sound of the ferry bell."
    calls = len(gateway.requests)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        assert (
            await client.put(path.replace(str(project_id), str(uuid4())), json={})
        ).status_code == 409
        first, again = await asyncio.gather(
            *(client.put(path, json={"preserve": keep}) for _ in range(2))
        )
        assert first.status_code == again.status_code == 200 and first.json() == again.json()
        assert (await client.put(path, json={})).status_code == 409
        child = UUID(first.json())
        await _wait_for(lambda: _run_status(sessions, child) is RunStatus.PAUSED)
        review = await blueprint.inspect(child)
        assert review.interrupt_id and source.blueprint_version_id in {
            a.version_id for a in review.artifacts
        }
        assert len(gateway.requests) == calls
        branch_pref = await client.put(
            f"/api/v1/projects/{project_id}/drafts/{source_id}/preferences/{uuid4()}",
            json={
                "expected_version": 0,
                "value": {
                    "text": "Let objects reveal mood.",
                    "scope": "branch",
                    "scene_id": source.scenes[0].scene_id,
                },
            },
        )
        assert branch_pref.status_code == 200, branch_pref.text
        assert all(
            p.id != UUID(branch_pref.json()["id"])
            for p in store.drafts.preferences(project_id, library.current_run_id or source_id)
        )
        plan = store.get_artifact_version(source.blueprint_version_id).content
        ending = plan["scene_plans"][-1]
        edit = await client.put(
            f"/api/v1/workflow-runs/{child}/blueprint/planning",
            json={
                "interrupt_id": review.interrupt_id,
                "parent_version_id": str(source.blueprint_version_id),
                "target": {
                    "section": "scene_plans",
                    "item_id": ending["id"],
                    "field": "required_elements",
                },
                "value": ["The unopened letter goes back across the river."],
            },
        )
        assert edit.status_code == 200, edit.text
        new_version = UUID(edit.json())
        scope_path = f"/api/v1/projects/{project_id}/drafts/{source_id}/branch-scope/{child}"
        assert (
            await client.post(
                scope_path, json={"version_id": str(source.blueprint_version_id), "save": True}
            )
        ).status_code == 409
        scoped = await client.post(
            scope_path,
            json={"version_id": str(new_version), "options": {"impact": "story"}, "save": True},
        )
        assert scoped.status_code == 200, scoped.text
        assert [s["action"] for s in scoped.json()["scenes"]] == ["rewrite", "check", "rewrite"]
        assert store.get_artifact_version(source.blueprint_version_id).content == plan
        assert (
            source_id
            == next(
                r for r in store.get_project_workspace(project_id).workflow_runs if r.id == child
            ).branch_source_draft_id
        )
        assert len(gateway.requests) == calls
        # A separate working blueprint from the same manuscript still sees the published ending.
        sibling = await client.put(path.rsplit("/", 1)[0] + f"/{uuid4()}", json={})
        assert sibling.status_code == 200
        sibling_id = UUID(sibling.json())
        await _wait_for(lambda: _run_status(sessions, sibling_id) is RunStatus.PAUSED)
        sibling_review = await blueprint.inspect(sibling_id)
        assert source.blueprint_version_id in {a.version_id for a in sibling_review.artifacts}
        assert new_version not in {a.version_id for a in sibling_review.artifacts}
        rejected = await client.put(
            f"/api/v1/workflow-runs/{sibling_id}/blueprint/logline",
            json={
                "interrupt_id": str(new_version),
                "parent_version_id": str(new_version),
                "logline": "This approval belongs to another branch.",
            },
        )
        assert rejected.status_code == 409
        assert len(gateway.requests) == calls
        await blueprint.resume(
            child,
            BlueprintHumanDecision(
                id=uuid4(),
                interrupt_id=str(new_version),
                action=BlueprintDecisionAction.APPROVE,
            ),
        )
    await _wait_for(
        lambda: _production_status(sessions, child) in {RunStatus.SUCCEEDED, RunStatus.FAILED},
        timeout_seconds=45,
    )
    branch_run = next(
        r
        for r in store.get_project_workspace(project_id).workflow_runs
        if r.parent_workflow_run_id == child and r.workflow_name == "scene_production"
    )
    assert branch_run.status == "succeeded", (branch_run.failure_detail, branch_run.error_message)
    finished = store.drafts.library(project_id)
    candidate = finished.drafts[-1]
    assert candidate.from_revisited_blueprint and candidate.source_run_id == source_id
    assert candidate.blueprint_version_id == new_version
    assert finished.current_run_id == library.current_run_id
    draft = store.drafts.read(project_id, candidate.run_id)
    assert draft.suggested_keep == keep and draft.can_revisit_blueprint
    assert [p.model_dump(mode="json") for p in draft.applied_preferences] == [branch_pref.json()]
    assert draft.scenes[-1].prose.endswith("back across the river.")
    assert "“Still here,” she said." in draft.scenes[0].prose
    assert draft.scenes[0].version_id != source.scenes[0].version_id
    assert draft.scenes[1].prose == source.scenes[1].prose
    assert (
        draft.rewrite_result and draft.scenes[1].scene_id not in draft.rewrite_result.writer_scenes
    )
    for req in gateway.requests[calls:]:
        if req.invocation.specialist_role == "scene_writer":
            payload = json.loads(req.messages[-1].content)
            packet = payload["producer_rewrite"]
            n = payload["assignment"]["unit_number"]
            assert packet["revisited_blueprint"] and packet["preserve"] == keep
            assert packet["source_scene"]["prose"] == source.scenes[n - 1].prose
            assert {new_version, source.scenes[n - 1].version_id} <= set(
                req.invocation.input_artifact_version_ids
            )
            assert "source_scene_events" not in packet
    with sessions() as session:
        run = session.get_one(WorkflowRun, candidate.run_id)
        fresh, _ = rewrite_context(session, run, "new-scene", 1, include_source=True)
        assert "source_scene" not in fresh and "protected_wording" not in fresh
        assert "creative_preferences" not in fresh
        assert fresh["preserve"] == keep
        reordered, _ = rewrite_context(
            session, run, source.scenes[0].scene_id, 2, include_source=True
        )
        assert reordered["source_scene"]["version_id"] == str(source.scenes[0].version_id)
        assert reordered["creative_preferences"][0]["text"] == "Let objects reveal mood."
        completion = next(e for e in run.events if e.event_type == "workflow.production.completed")
        bible = session.get_one(
            ArtifactVersion, UUID(completion.payload["final_story_bible_version_id"])
        )
        assert bible.content["source_blueprint_version_id"] == str(new_version)
        assert [s["artifact_version_id"] for s in bible.content["accepted_scenes"]] == [
            str(s.version_id) for s in draft.scenes
        ]
    assert any(s.changed for s in store.drafts.compare(project_id, source_id, candidate.run_id))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        preview_url = f"/api/v1/projects/{project_id}/drafts/{candidate.run_id}/rewrite-scope"
        local = await client.post(
            preview_url,
            json={
                "scope": {"impact": "wording"},
                "notes": [{"scene_number": 3, "text": "Shorten the last line."}],
            },
        )
        assert [r["action"] for r in local.json()["scenes"]] == ["carry", "carry", "rewrite"]
        repeated = await client.post(
            preview_url,
            json={"scope": {"impact": "wording"}, "preferences_only": True, "notes": []},
        )
        assert [r["action"] for r in repeated.json()["scenes"]] == ["rewrite", "check", "check"]
    assert exports.render(project_id, "markdown").content == default_export
    store.drafts.select(project_id, candidate.run_id)
    assert exports.render(project_id, "markdown").content != old_export
    assert exports.render(project_id, "markdown", source_id).content == old_export
    assert store.drafts.read(project_id, source_id) == source
    # A subsequent ordinary rewrite uses the new blueprint and candidate's prose.
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.put(
            f"/api/v1/projects/{project_id}/drafts/{candidate.run_id}/rewrites/{uuid4()}",
            json={"notes": [{"scene_number": 3, "text": "Clarify the new ending."}]},
        )
    assert response.status_code == 200
    later_id = UUID(response.json())
    await _wait_for(
        lambda: _run_status(sessions, later_id) is RunStatus.SUCCEEDED, timeout_seconds=45
    )
    later = store.drafts.read(project_id, later_id)
    assert (
        later.blueprint_version_id == new_version
        and "back across the river." in later.scenes[-1].prose
    )
    assert "“Still here,” she said." in later.scenes[0].prose
    assert store.drafts.library(project_id).current_run_id == candidate.run_id


async def _exercise_scoped_rewrites(
    sessions: sessionmaker[Session], project_id: UUID, gateway: RewriteGateway
) -> None:
    store = WorkspaceStore(sessions)
    source_id = store.drafts.library(project_id).drafts[0].run_id
    source = store.drafts.read(project_id, source_id)
    api = f"/api/v1/projects/{project_id}/drafts/{source_id}"

    async def wait_for_completion(run_id: UUID) -> None:
        await _wait_for(
            lambda: _run_status(sessions, run_id) in {RunStatus.SUCCEEDED, RunStatus.FAILED},
            timeout_seconds=40,
        )

    async with AsyncClient(
        transport=ASGITransport(app=create_app(workspace_store=store)), base_url="http://test"
    ) as client:
        cost = {}
        for impact, expect in [
            ("wording", ["carry", "rewrite", "check"]),
            ("story", ["check", "rewrite", "check"]),
            ("full", ["rewrite"] * 3),
        ]:
            body = {
                "scope": {"impact": impact},
                "notes": [{"text": "Change the middle exchange.", "scene_number": 2}],
            }
            start = len(gateway.requests)
            plan = await client.post(api + "/rewrite-scope", json=body)
            assert plan.status_code == 200, plan.text
            assert [s["action"] for s in plan.json()["scenes"]] == expect
            widened = await client.post(
                api + "/rewrite-scope",
                json={**body, "scope": {"impact": impact, "widen": [source.scenes[0].scene_id]}},
            )
            assert widened.json()["scenes"][0]["action"] == "rewrite"
            submit = api + f"/rewrites/{uuid4()}"
            assert (
                await client.put(submit, json={**body, "preview_key": "0" * 64})
            ).status_code == 409
            assert len(gateway.requests) == start
            accepted = await client.put(submit, json={**body, "preview_key": plan.json()["key"]})
            assert accepted.status_code == 200, accepted.text
            job = UUID(accepted.json())
            await wait_for_completion(job)
            with sessions() as session:
                run = session.get_one(WorkflowRun, job)
                assert run.status == RunStatus.SUCCEEDED, run.error_message
                done = next(
                    e.payload for e in run.events if e.event_type == "workflow.production.completed"
                )
                canon = session.get_one(ArtifactVersion, UUID(done["final_story_bible_version_id"]))
                assert [s["artifact_version_id"] for s in canon.content["accepted_scenes"]] == done[
                    "accepted_scene_version_ids"
                ]
            candidate = store.drafts.read(project_id, job)
            result = candidate.rewrite_result
            assert result and result.plan.key == plan.json()["key"]
            if impact == "wording":
                assert candidate.scenes[0].version_id == source.scenes[0].version_id
                assert result.prose_unchanged == [source.scenes[i].scene_id for i in [0, 2]]
            if impact != "full":
                assert result.writer_scenes == [source.scenes[1].scene_id]
            cost[impact] = result.model_calls
            assert result.model_calls == len(gateway.requests) - start
        assert cost == {"wording": 7, "story": 10, "full": 12}
        dependent = {
            "scope": {"impact": "story"},
            "notes": [{"text": "The passenger learns first.", "scene_number": 2}],
        }
        prediction = (await client.post(api + "/rewrite-scope", json=dependent)).json()
        assert prediction["scenes"][2]["action"] == "check"
        accepted = await client.put(
            api + f"/rewrites/{uuid4()}", json={**dependent, "preview_key": prediction["key"]}
        )
        job = UUID(accepted.json())
        await wait_for_completion(job)
        with sessions() as session:
            completed = session.get_one(WorkflowRun, job)
            assert completed.status == RunStatus.SUCCEEDED, completed.error_message
        repaired = store.drafts.read(project_id, job)
        assert (
            repaired.rewrite_result
            and repaired.scenes[2].scene_id in repaired.rewrite_result.writer_scenes
        )
        assert repaired.scenes[2].prose.endswith("Only now did the porter understand.")
        assert store.drafts.read(project_id, source_id) == source


async def _exercise_passages(
    sessions: sessionmaker[Session],
    project_id: UUID,
    client: AsyncClient,
    gateway: RewriteGateway,
    worker: WorkflowWorker,
) -> None:
    path = f"/api/v1/projects/{project_id}/drafts"
    original_id = (await client.get(path)).json()["current_run_id"]
    original = (await client.get(f"{path}/{original_id}")).json()
    scene = original["scenes"][0]
    old = scene["prose"].split()[0]
    anchor = {
        "draft_id": original_id,
        "scene_version_id": scene["version_id"],
        "start": 0,
        "end": len(old),
        "quote": old,
    }
    wording = "“Still here,” she said."
    edit = {"passage": anchor, "replacement": wording, "changes_fact": True}
    edit_url = f"{path}/{original_id}/passage-edits/{uuid4()}"
    calls = len(gateway.requests)
    assert (
        await client.put(edit_url, json={**edit, "passage": {**anchor, "quote": "x" * len(old)}})
    ).status_code == 409
    a, b = await asyncio.gather(client.put(edit_url, json=edit), client.put(edit_url, json=edit))
    assert a.status_code == b.status_code == 200 and a.json() == b.json()
    edited_id = a.json()
    assert (await client.put(edit_url, json={**edit, "replacement": "other"})).status_code == 409
    edited = (await client.get(f"{path}/{edited_id}")).json()
    assert edited["scenes"][0]["prose"] == wording + scene["prose"][len(old) :]
    assert edited["scenes"][1:] == original["scenes"][1:]
    changes = (await client.get(f"{path}/{edited_id}/comparison/{original_id}")).json()
    assert [
        (b["kind"], b["paragraphs"], b["scope"])
        for b in changes[0]["blocks"]
        if b["kind"] != "kept"
    ] == [("removed", [old], "selected"), ("added", [wording], "selected")]
    with sessions() as s:
        version = s.get_one(ArtifactVersion, UUID(edited["scenes"][0]["version_id"]))
        assert version.parent_version_id == UUID(scene["version_id"])
        assert version.created_by_invocation_id is None
    assert (await client.get(f"{path}/{original_id}")).json() == original
    assert (await client.put(f"{path}/{edited_id}/selection")).status_code == 409
    assert (await client.get(path)).json()["current_run_id"] == original_id
    second = edited["scenes"][1]
    quote = second["prose"][:12]
    note = {
        "scene_number": 2,
        "passage": {
            "draft_id": edited_id,
            "scene_version_id": second["version_id"],
            "start": 0,
            "end": len(quote),
            "quote": quote,
        },
        "intent": "example",
        "text": "Only the bell answered.",
    }
    note_path = f"{path}/{edited_id}/passage-notes/{uuid4()}"
    preview = await client.post(
        f"{path}/{edited_id}/rewrite-scope", json={"notes": [note], "scope": {"impact": "wording"}}
    )
    assert [row["action"] for row in preview.json()["scenes"]] == ["rewrite", "rewrite", "check"]
    assert "story fact" in preview.json()["scenes"][0]["reason"]
    saved = await client.put(note_path, json=note)
    assert saved.status_code == 200
    assert (await client.put(note_path, json=note)).json() == saved.json()
    assert (await client.get(f"{path}/{edited_id}")).json()["saved_notes"] == [saved.json()]
    assert (await client.put(note_path, json={**note, "scene_number": 1})).status_code == 409
    rewrite_url = f"{path}/{edited_id}/rewrites/{uuid4()}"
    assert (
        await client.put(rewrite_url, json={"notes": [{**note, "passage": anchor}]})
    ).status_code == 409
    direction = {**note, "intent": "note", "text": "Slow down this moment."}
    response = await client.put(rewrite_url, json={"notes": [note, direction]})
    assert response.status_code == 200
    assert len(gateway.requests) == calls
    await worker.start()
    candidate_id = UUID(response.json())
    await _wait_for(
        lambda: _run_status(sessions, candidate_id) is RunStatus.SUCCEEDED, timeout_seconds=40
    )
    candidate = (await client.get(f"{path}/{candidate_id}")).json()
    assert candidate["scenes"][0]["prose"] == "At first light, " + edited["scenes"][0]["prose"]
    changes = (await client.get(f"{path}/{candidate_id}/comparison/{edited_id}")).json()
    assert any(b["scope"] == "boundary" and b["kind"] == "added" for b in changes[0]["blocks"])
    assert (await client.put(f"{path}/{candidate_id}/selection")).status_code == 200
    lookup = ProjectExportStore(sessions)
    assert wording.encode() in lookup.render(project_id, "markdown").content
    assert wording.encode() not in lookup.render(project_id, "markdown", UUID(original_id)).content
    delivered = set()
    for req in gateway.requests[calls:]:
        payload = json.loads(req.messages[-1].content)
        packet = payload.get("producer_rewrite", {})
        if req.invocation.specialist_role == "scene_writer":
            assert packet["continuity_changes"][0]["after"] == wording
            if payload["assignment"]["unit_number"] == 2:
                assert [p["intent"] for p in packet["passage_notes"]] == ["example", "note"]
                assert all(p["passage"]["quote"] == quote for p in packet["passage_notes"])
                assert UUID(second["version_id"]) in req.invocation.input_artifact_version_ids
                delivered.add("passage")
            else:
                assert "passage_notes" not in packet
        if "continuity_changes" in packet:
            delivered.add(req.invocation.specialist_role)
    assert {"passage", "scene_writer", "scene_critic", "continuity_supervisor"} <= delivered
    # A later pass starts from the new position of the protected quotation.
    more = await client.put(
        f"{path}/{candidate_id}/rewrites/{uuid4()}", json={"notes": [{"text": "Keep the tone."}]}
    )
    assert more.status_code == 200
    await _wait_for(
        lambda: _run_status(sessions, UUID(more.json())) is RunStatus.SUCCEEDED, timeout_seconds=40
    )


async def _edit_review(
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
        current = second.json()
        for section, field, value in (
            ("characters", "motivation", "To repay the old ferryman."),
            ("relationships", "tension", "Neither can afford the fare."),
            ("locations", "atmosphere", "A salt wind rattles the landing."),
            ("world_rules", "rationale", "Only the ferryman remembers the price."),
            ("world_summary", "world_summary", "The crossing is paid in memories."),
            ("proposed_ending", "proposed_ending", "The courier leaves the letter at the pier."),
            ("beats", "purpose", "Make the price of passage clear."),
            ("scene_plans", "required_elements", ["The chipped brass fare token"]),
        ):
            before = workspace.get_artifact_version(UUID(current))
            root = section in {"world_summary", "proposed_ending"}
            item = before.content if root else before.content[section][0]
            patch = {
                "interrupt_id": current,
                "parent_version_id": current,
                "target": {"section": section, "item_id": item.get("id"), "field": field},
                "value": value,
            }
            saved = await client.put(f"{path}/blueprint/planning", json=patch)
            assert saved.status_code == 200, saved.text
            current = saved.json()
            again = await client.put(f"{path}/blueprint/planning", json=patch)
            assert again.json() == current
            after = workspace.get_artifact_version(UUID(current))
            assert after.producer_field == field
            assert after.previous_logline is None
            assert (
                workspace.get_artifact_version(before.selected_version.id).content == before.content
            )
            if root:
                assert after.content[field] == value
            else:
                assert after.content[section][0][field] == value
            for key, version in (after.planning_sources or {}).items():
                old_version = (before.planning_sources or {})[key]
                if old_version != version:
                    source = workspace.get_artifact_version(version)
                    assert source.selected_version.parent_version_id == old_version
                    assert source.producer_field == field
                    assert source.content == after.content[section][0]
        bad_ref = {
            **patch,
            "interrupt_id": current,
            "parent_version_id": current,
            "target": {**patch["target"], "field": "location_id"},
            "value": "unknown_place",
        }
        rejected = await client.put(f"{path}/blueprint/planning", json=bad_ref)
        assert rejected.status_code == 409
        assert (
            "location" in rejected.json()["detail"] and "unknown_place" in rejected.json()["detail"]
        )
        assert (
            await client.put(f"{path}/blueprint/planning", json={**patch, "value": ["stale"]})
        ).status_code == 409
        assert (await service.inspect(run_id)).interrupt_id == current
        return UUID(current)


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
