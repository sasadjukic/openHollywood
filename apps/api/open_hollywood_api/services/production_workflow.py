"""SQLite-backed execution service for approved-Blueprint scene production."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, NoReturn, cast
from uuid import UUID, uuid5

import aiosqlite
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.types import StateSnapshot
from open_hollywood_engine.artifacts import (
    ArtifactKind,
    Character,
    ScenePlan,
    StoryBible,
    StoryBlueprint,
)
from open_hollywood_engine.artifacts.blueprint_integrity import blueprint_name_observations
from open_hollywood_engine.evaluations import canonical_sha256
from open_hollywood_engine.models import (
    ModelCallBudget,
    ModelDeployment,
    ModelProfileConfiguration,
)
from open_hollywood_engine.workflows import (
    PRODUCTION_NODE_DEFINITIONS,
    SCENE_PRODUCTION_GRAPH_VERSION,
    SCENE_PRODUCTION_PROMPT_TEMPLATE_VERSION,
    SCENE_PRODUCTION_WORKFLOW_NAME,
    ArtifactReference,
    CharacterTurnResult,
    CharacterTurnTask,
    ContinuityRevisionLimitError,
    CritiqueRevisionLimitError,
    DialogueSubgraphExecutor,
    DirectorBriefingResult,
    DirectorBriefingTask,
    DirectorEvaluationResult,
    DirectorEvaluationTask,
    ProductionCharacterReference,
    ProductionCompiledGraph,
    ProductionGraphState,
    ProductionNode,
    ProductionUnitInput,
    RunBudget,
    RunControlCommand,
    SceneProductionExecutor,
    SceneProductionInput,
    SceneProductionResult,
    SceneProductionWorkflowObserver,
    build_scene_production_graph,
    initial_production_state,
    production_result_from_state,
)
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, sessionmaker

from open_hollywood_api.persistence.models import (
    Artifact,
    ArtifactStatus,
    ArtifactVersion,
    RunStatus,
    WorkflowEvent,
    WorkflowRun,
)
from open_hollywood_api.persistence.secret_policy import active_secret_guard
from open_hollywood_api.services.blueprint_review import matches_approved_lineage, planning_sources
from open_hollywood_api.services.creative_preferences import freeze_preferences
from open_hollywood_api.services.producer_direction import changes, frozen_plan
from open_hollywood_api.services.rewrite_scope import (
    ScopeOptions,
    ScopePreview,
    plan_scope,
    review_copy_id,
)
from open_hollywood_api.services.run_controls import (
    RunControlError,
    RunControlResult,
    RunControlStore,
    WorkflowPausedSignal,
    WorkflowStoppedSignal,
    abandon_active_interval,
    finish_active_interval,
    start_active_interval,
)
from open_hollywood_api.services.workflow_cancellation import run_with_invocation_cleanup
from open_hollywood_api.services.workflow_recovery import reconcile_interrupted_invocations

MAX_PRODUCTION_GRAPH_STEPS = 128
AGENTIC_BENCHMARK_PRODUCTION_MAX_REVISION_CYCLES = 2
LOCAL_PRODUCTION_INPUT_TOKEN_BUDGET = 20_000
CLOUD_PRODUCTION_INPUT_TOKEN_BUDGET = 24_000
OPENAI_PRODUCTION_PER_CALL_INPUT_TOKENS = 96_000


@dataclass(frozen=True, slots=True)
class SceneProductionWorkflowExecution:
    """Latest durable state of one benchmark scene-production run."""

    workflow_run_id: UUID
    checkpoint_id: str
    status: RunStatus
    result: SceneProductionResult | None


class SceneProductionWorkflowRunError(RuntimeError):
    """Raised for invalid or incompatible production-run transitions."""


class SqlAlchemySceneProductionObserver(SceneProductionWorkflowObserver):
    """Mirror production nodes into run budgets and append-only events."""

    def __init__(
        self,
        session_factory: sessionmaker[Session],
        run_controls: RunControlStore,
    ) -> None:
        self._session_factory = session_factory
        self._run_controls = run_controls

    async def node_started(
        self,
        workflow_run_id: UUID,
        node: ProductionNode,
    ) -> None:
        await asyncio.to_thread(self._node_started, workflow_run_id, node)

    def _node_started(
        self,
        workflow_run_id: UUID,
        node: ProductionNode,
    ) -> None:
        self._run_controls.before_node(
            workflow_run_id,
            node.value,
            includes_model_call=(PRODUCTION_NODE_DEFINITIONS[node].specialist_role is not None),
            default_max_graph_steps=MAX_PRODUCTION_GRAPH_STEPS,
        )
        with self._session_factory.begin() as session:
            run = _require_run(session, workflow_run_id)
            run.status = RunStatus.RUNNING
            run.current_node = node.value
            run.started_at = run.started_at or datetime.now(UTC)
            start_active_interval(run)
            run.error_code = None
            run.error_message = None
            _add_event(
                session,
                workflow_run_id,
                "workflow.node.started",
                {"node": node.value},
                source=node.value,
            )

    async def node_completed(
        self,
        workflow_run_id: UUID,
        node: ProductionNode,
        artifacts: tuple[ArtifactReference, ...],
    ) -> None:
        await asyncio.to_thread(
            self._node_completed,
            workflow_run_id,
            node,
            artifacts,
        )

    def _node_completed(
        self,
        workflow_run_id: UUID,
        node: ProductionNode,
        artifacts: tuple[ArtifactReference, ...],
    ) -> None:
        with self._session_factory.begin() as session:
            run = _require_run(session, workflow_run_id)
            finish_active_interval(run)
            if node is ProductionNode.ACCEPT:
                for reference in artifacts:
                    version = session.get(ArtifactVersion, reference.version_id)
                    if version is not None and reference.kind in {
                        ArtifactKind.SCENE_DRAFT,
                        ArtifactKind.STORY_BIBLE_UPDATE,
                        ArtifactKind.STORY_BIBLE,
                    }:
                        version.artifact.status = ArtifactStatus.APPROVED
            _add_event(
                session,
                workflow_run_id,
                "workflow.node.completed",
                {
                    "node": node.value,
                    "output_artifacts": [_artifact_payload(reference) for reference in artifacts],
                },
                source=node.value,
            )


class _DisabledDialogueExecutor(DialogueSubgraphExecutor):
    async def brief(self, task: DirectorBriefingTask) -> DirectorBriefingResult:
        del task
        return _dialogue_disabled()

    async def perform(self, task: CharacterTurnTask) -> CharacterTurnResult:
        del task
        return _dialogue_disabled()

    async def evaluate(
        self,
        task: DirectorEvaluationTask,
    ) -> DirectorEvaluationResult:
        del task
        return _dialogue_disabled()


def _dialogue_disabled() -> NoReturn:
    raise SceneProductionWorkflowRunError(
        "benchmark production does not enable the optional dialogue subgraph"
    )


class SceneProductionService:
    """Materialize an approved handoff and run the durable production graph."""

    def __init__(
        self,
        *,
        database_path: Path,
        session_factory: sessionmaker[Session],
        executor: SceneProductionExecutor,
        cost_ceiling_usd: Decimal | None = None,
    ) -> None:
        if cost_ceiling_usd is not None and (
            not cost_ceiling_usd.is_finite() or cost_ceiling_usd < Decimal("0.20")
        ):
            raise ValueError("cost_ceiling_usd must be at least the per-call ceiling")
        self._database_path = database_path
        self._session_factory = session_factory
        self._executor = executor
        self._cost_ceiling_usd = cost_ceiling_usd
        self._connection: aiosqlite.Connection | None = None
        self._checkpointer: AsyncSqliteSaver | None = None
        self._graph: ProductionCompiledGraph | None = None
        self._run_controls = RunControlStore(session_factory)
        self._observer = SqlAlchemySceneProductionObserver(
            session_factory,
            self._run_controls,
        )

    async def __aenter__(self) -> SceneProductionService:
        self._connection = await aiosqlite.connect(str(self._database_path))
        await self._connection.execute("PRAGMA journal_mode=WAL")
        await self._connection.execute("PRAGMA busy_timeout=5000")
        await self._connection.commit()
        serializer = JsonPlusSerializer(allowed_msgpack_modules=None)
        self._checkpointer = AsyncSqliteSaver(self._connection, serde=serializer)
        self._graph = build_scene_production_graph(
            self._executor,
            _DisabledDialogueExecutor(),
            checkpointer=self._checkpointer,
            observer=self._observer,
        )
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> None:
        del exc_type, exc_value, traceback
        if self._connection is not None:
            await self._connection.close()
        self._connection = None
        self._checkpointer = None
        self._graph = None

    async def execute(
        self,
        blueprint_run_id: UUID,
        approved_blueprint: ArtifactReference,
    ) -> SceneProductionWorkflowExecution:
        """Create or resume production from one exact approved Blueprint."""
        graph, checkpointer = self._require_open()
        try:
            production = await self.prepare(
                blueprint_run_id,
                approved_blueprint,
            )
        except Exception as error:
            await asyncio.to_thread(
                self._fail_handoff,
                blueprint_run_id,
                approved_blueprint,
                error,
            )
            raise
        return await self._execute_prepared(production, graph, checkpointer)

    async def execute_rewrite(self, run_id: UUID) -> SceneProductionWorkflowExecution:
        """Resume the candidate's own graph using the source draft's exact approval."""
        graph, checkpointer = self._require_open()
        try:
            production = await asyncio.to_thread(self._prepare_rewrite, run_id)
        except Exception as error:
            await asyncio.to_thread(self._fail_run, run_id, error)
            raise
        return await self._execute_prepared(production, graph, checkpointer)

    def _prepare_rewrite(self, run_id: UUID) -> SceneProductionInput:
        with self._session_factory() as session:
            run = _require_run(session, run_id)
            source = (
                session.get(WorkflowRun, run.parent_workflow_run_id)
                if run.parent_workflow_run_id
                else None
            )
            if (
                source is None
                or source.project_id != run.project_id
                or source.status is not RunStatus.SUCCEEDED
                or source.workflow_name != SCENE_PRODUCTION_WORKFLOW_NAME
                or "producer_rewrite" not in run.input_state
                or source.input_state.get("approved_blueprint_version_id")
                != run.input_state.get("approved_blueprint_version_id")
            ):
                raise SceneProductionWorkflowRunError("The source draft lineage is unavailable.")
            blueprint_run_id = _uuid_input(source.input_state, "blueprint_workflow_run_id")
            version = session.get(
                ArtifactVersion, _uuid_input(source.input_state, "approved_blueprint_version_id")
            )
            if version is None:
                raise SceneProductionWorkflowRunError(
                    "The source draft's blueprint is unavailable."
                )
            reference = _reference(version)
        return self._materialize_handoff(blueprint_run_id, reference, rewrite_run_id=run_id)

    async def _execute_prepared(
        self,
        production: SceneProductionInput,
        graph: ProductionCompiledGraph,
        checkpointer: AsyncSqliteSaver,
    ) -> SceneProductionWorkflowExecution:
        max_steps, status = self._run_configuration(production.workflow_run_id)
        if status is RunStatus.SUCCEEDED:
            return await self.inspect(production.workflow_run_id)
        if status is RunStatus.PAUSED:
            return await self.inspect(production.workflow_run_id)
        if status not in {RunStatus.PENDING, RunStatus.RUNNING, RunStatus.FAILED}:
            raise SceneProductionWorkflowRunError(
                f"production cannot execute from status {status.value}"
            )
        if status is RunStatus.RUNNING:
            await asyncio.to_thread(
                self._recover_interrupted_run,
                production.workflow_run_id,
            )
        config = _graph_config(production.workflow_run_id, max_steps)
        existing = await checkpointer.aget_tuple(config)
        graph_input = None if existing is not None else initial_production_state(production)
        try:
            await run_with_invocation_cleanup(graph.ainvoke(graph_input, config=config))
            self._run_controls.execution_boundary(production.workflow_run_id)
        except (WorkflowPausedSignal, WorkflowStoppedSignal):
            await self._sync_checkpoint(production.workflow_run_id, graph, config)
            return await self.inspect(production.workflow_run_id)
        except Exception as error:
            await asyncio.to_thread(
                self._fail_run,
                production.workflow_run_id,
                error,
            )
            await self._sync_checkpoint(production.workflow_run_id, graph, config)
            raise
        snapshot = await graph.aget_state(config)
        state = _snapshot_state(snapshot)
        result = production_result_from_state(state)
        checkpoint_id = await self._sync_checkpoint(
            production.workflow_run_id,
            graph,
            config,
            snapshot=snapshot,
        )
        await asyncio.to_thread(
            self._complete_run,
            production.workflow_run_id,
            result,
        )
        return SceneProductionWorkflowExecution(
            workflow_run_id=production.workflow_run_id,
            checkpoint_id=checkpoint_id,
            status=RunStatus.SUCCEEDED,
            result=result,
        )

    async def prepare(
        self,
        blueprint_run_id: UUID,
        approved_blueprint: ArtifactReference,
    ) -> SceneProductionInput:
        """Idempotently persist the approved, immutable production handoff."""
        return await asyncio.to_thread(
            self._materialize_handoff,
            blueprint_run_id,
            approved_blueprint,
        )

    async def queue_retry_from_node(
        self,
        workflow_run_id: UUID,
        command: RunControlCommand,
    ) -> RunControlResult:
        """Requeue a failed production node from its durable checkpoint."""
        result = self._run_controls.begin_retry(workflow_run_id, command)
        if result.resulting_workflow_run_id is not None:
            return result
        try:
            target = ProductionNode(command.target_node or "")
            with self._session_factory() as session:
                run = _require_run(session, workflow_run_id)
                if (
                    run.workflow_name != SCENE_PRODUCTION_WORKFLOW_NAME
                    or run.graph_version != SCENE_PRODUCTION_GRAPH_VERSION
                ):
                    raise RunControlError("retry target is not a compatible scene-production run")
                if run.current_node != target.value:
                    raise RunControlError("production retry must start at the failed node")
            return self._run_controls.complete_checkpoint_retry(command.id)
        except Exception as error:
            self._run_controls.fail_command(command.id, error)
            if isinstance(error, RunControlError):
                raise
            raise RunControlError("retry target is not a registered production node") from error

    async def inspect(
        self,
        workflow_run_id: UUID,
    ) -> SceneProductionWorkflowExecution:
        """Read the latest production checkpoint without advancing it."""
        graph, _ = self._require_open()
        max_steps, status = self._run_configuration(workflow_run_id)
        snapshot = await graph.aget_state(_graph_config(workflow_run_id, max_steps))
        checkpoint_id = _checkpoint_id(snapshot)
        state = _snapshot_state(snapshot)
        result = (
            production_result_from_state(state)
            if state.get("production_complete") is True
            else None
        )
        return SceneProductionWorkflowExecution(
            workflow_run_id=workflow_run_id,
            checkpoint_id=checkpoint_id,
            status=status,
            result=result,
        )

    def _materialize_handoff(
        self,
        blueprint_run_id: UUID,
        approved_blueprint: ArtifactReference,
        *,
        rewrite_run_id: UUID | None = None,
    ) -> SceneProductionInput:
        with self._session_factory.begin() as session:
            blueprint_run = _require_run(session, blueprint_run_id)
            if blueprint_run.status is not RunStatus.SUCCEEDED:
                raise SceneProductionWorkflowRunError(
                    "scene production requires a successfully approved Blueprint run"
                )
            blueprint_version = _load_version(
                session,
                approved_blueprint,
                project_id=blueprint_run.project_id,
            )
            if (
                rewrite_run_id is None
                and blueprint_version.artifact.status is not ArtifactStatus.APPROVED
            ):
                raise SceneProductionWorkflowRunError(
                    "scene production requires an approved Blueprint artifact"
                )
            if (
                approved_blueprint.kind is not ArtifactKind.STORY_BLUEPRINT
                or not matches_approved_lineage(session, blueprint_run, blueprint_version)
            ):
                raise SceneProductionWorkflowRunError(
                    "approved Blueprint lineage does not match its workflow run"
                )
            blueprint = StoryBlueprint.model_validate(blueprint_version.content)
            scene_plans = tuple(
                _materialize_schema_artifact(
                    session,
                    project_id=blueprint_run.project_id,
                    artifact_key=f"scene_plan_{plan.id}",
                    kind=ArtifactKind.SCENE_PLAN,
                    title=plan.title,
                    content=plan,
                    summary="Materialized from the approved Story Blueprint.",
                    source_blueprint_version_id=approved_blueprint.version_id,
                )
                for plan in blueprint.scene_plans
            )
            sources = planning_sources(session, blueprint_version)
            character_references = {
                character.id: _matching_character_reference(
                    session,
                    blueprint_run.project_id,
                    character,
                    sources.get(f"character_{character.id}"),
                )
                for character in blueprint.characters
            }
            initial_bible = StoryBible(
                source_blueprint_version_id=approved_blueprint.version_id,
                character_ids=tuple(character.id for character in blueprint.characters),
                relationship_ids=tuple(relationship.id for relationship in blueprint.relationships),
                location_ids=tuple(location.id for location in blueprint.locations),
                world_rule_ids=tuple(rule.id for rule in blueprint.world_rules),
            )
            initial_bible_reference = _materialize_schema_artifact(
                session,
                project_id=blueprint_run.project_id,
                artifact_key="canonical_story_bible",
                kind=ArtifactKind.STORY_BIBLE,
                title="Canonical Story Bible",
                content=initial_bible,
                summary="Initialized deterministically from the approved Story Blueprint.",
                source_blueprint_version_id=approved_blueprint.version_id,
            )
            profile_id = _uuid_input(blueprint_run.input_state, "model_profile_id")
            configuration = dict(
                _mapping_input(
                    blueprint_run.input_state,
                    "model_profile_configuration",
                )
            )
            profile_configuration = ModelProfileConfiguration.from_data(configuration)
            configuration_sha256 = _text_input(
                blueprint_run.input_state,
                "model_profile_configuration_sha256",
            )
            run_seed = _integer_input(blueprint_run.input_state, "run_seed")
            constraints = dict(_mapping_input(blueprint_run.input_state, "benchmark_constraints"))
            production_run_id = rewrite_run_id or uuid5(
                blueprint_run_id,
                "agentic-scene-production-workflow",
            )
            production_run = session.get(WorkflowRun, production_run_id)
            if rewrite_run_id and production_run is None:
                raise SceneProductionWorkflowRunError("The rewrite request is unavailable.")
            frozen_budget = (
                RunBudget.from_data(
                    production_run.budget,
                    default_max_graph_steps=MAX_PRODUCTION_GRAPH_STEPS,
                )
                if production_run is not None
                else None
            )
            cloud_model = profile_configuration.models[ModelDeployment.CLOUD]
            average_input_tokens = (
                CLOUD_PRODUCTION_INPUT_TOKEN_BUDGET
                if cloud_model is not None
                else LOCAL_PRODUCTION_INPUT_TOKEN_BUDGET
            )
            per_call_input_tokens = average_input_tokens
            if frozen_budget is not None:
                per_call_input_tokens = frozen_budget.per_call_input_tokens
            elif (
                blueprint_run.input_state.get("execution_kind") == "interactive"
                and profile_configuration.role_assignments["scene_critic"] is ModelDeployment.CLOUD
                and cloud_model is not None
                and cloud_model.provider == "openai"
            ):
                # A critic sends the draft, its evidence and the structured schema in one call.
                per_call_input_tokens = OPENAI_PRODUCTION_PER_CALL_INPUT_TOKENS
            call_budget = ModelCallBudget(
                max_input_tokens=per_call_input_tokens,
                max_output_tokens=(
                    frozen_budget.per_call_output_tokens if frozen_budget is not None else 8_000
                ),
                max_cost_usd=(
                    frozen_budget.per_call_cost_usd
                    if frozen_budget is not None
                    else Decimal("0.20")
                ),
            )
            units = tuple(
                ProductionUnitInput(
                    unit_id=plan.id,
                    unit_number=plan.scene_number,
                    plan=plan_reference,
                    characters=tuple(
                        ProductionCharacterReference(
                            character_id=character_id,
                            artifact=character_references[character_id],
                        )
                        for character_id in plan.character_ids
                    ),
                )
                for plan, plan_reference in zip(
                    blueprint.scene_plans,
                    scene_plans,
                    strict=True,
                )
            )
            provisional = SceneProductionInput(
                workflow_run_id=production_run_id,
                model_profile_id=profile_id,
                approved_blueprint=approved_blueprint,
                initial_story_bible=initial_bible_reference,
                units=units,
                global_context_artifacts=(),
                call_budget=call_budget,
                prompt_template_version=(
                    str(production_run.input_state.get("production_prompt_template_version", "59"))
                    if production_run is not None
                    else SCENE_PRODUCTION_PROMPT_TEMPLATE_VERSION
                ),
                maximum_revision_cycles=(AGENTIC_BENCHMARK_PRODUCTION_MAX_REVISION_CYCLES),
            )
            budget = frozen_budget or RunBudget(
                max_graph_steps=provisional.max_graph_steps,
                max_model_calls=_maximum_production_model_calls(provisional),
                max_input_tokens=(
                    _maximum_production_model_calls(provisional) * average_input_tokens
                ),
                max_output_tokens=(
                    _maximum_production_model_calls(provisional) * call_budget.max_output_tokens
                ),
                max_cost_usd=(
                    self._cost_ceiling_usd
                    if self._cost_ceiling_usd is not None
                    else Decimal(_maximum_production_model_calls(provisional))
                    * call_budget.max_cost_usd
                ),
                max_wall_clock_seconds=7_200,
                per_call_input_tokens=call_budget.max_input_tokens,
                per_call_output_tokens=call_budget.max_output_tokens,
                per_call_cost_usd=call_budget.max_cost_usd,
            )
            expected_input = {
                "benchmark_constraints": constraints,
                "blueprint_workflow_run_id": str(blueprint_run_id),
                "approved_blueprint_version_id": str(approved_blueprint.version_id),
                "model_profile_id": str(profile_id),
                "model_profile_configuration": configuration,
                "model_profile_configuration_sha256": configuration_sha256,
                "run_seed": run_seed,
            }
            if (
                production_run is None
                or "production_prompt_template_version" in production_run.input_state
            ):
                expected_input["production_prompt_template_version"] = (
                    provisional.prompt_template_version
                )
            for optional_key in (
                "benchmark_campaign_id",
                "benchmark_case_id",
                "execution_kind",
            ):
                optional_value = blueprint_run.input_state.get(optional_key)
                if optional_value is not None:
                    if not isinstance(optional_value, str) or not optional_value:
                        raise SceneProductionWorkflowRunError(
                            f"Blueprint workflow input {optional_key!r} must be text"
                        )
                    expected_input[optional_key] = optional_value
            if rewrite_run_id and production_run:
                expected_input["producer_rewrite"] = production_run.input_state["producer_rewrite"]
            elif branch := blueprint_run.input_state.get("draft_branch"):
                # A resumed production retains the snapshot from its first handoff.
                branch_input = dict(branch)
                if production_run is None:
                    source = _require_run(session, UUID(branch["source_run_id"]))
                    if source.project_id != blueprint_run.project_id:
                        raise SceneProductionWorkflowRunError(
                            "The source draft belongs to another project."
                        )
                    preferences = freeze_preferences(
                        session, source, [s.id for s in blueprint.scene_plans]
                    )
                else:
                    preferences = production_run.input_state.get("draft_branch", {}).get(
                        "preferences", []
                    )
                if preferences:
                    branch_input["preferences"] = preferences
                if production_run is None:
                    choice = branch.get("scope_choice", {})
                    opts = (
                        ScopeOptions.model_validate(choice["options"])
                        if choice.get("version_id") == str(blueprint_version.id)
                        else ScopeOptions(impact="full")
                    )
                    preview, history = plan_scope(
                        session, source, blueprint_version, branch_input, opts, branch=True
                    )
                    branch_input.update(
                        scope_plan=preview.model_dump(mode="json"), reuse_history=history
                    )
                    if opts.impact in {"story", "full"}:
                        base = session.get_one(
                            ArtifactVersion, UUID(branch["source_blueprint_version_id"])
                        )
                        branch_input["scene_changes"] = {
                            sid: " ".join(dict.fromkeys(fields.values()))[:480]
                            for sid, fields in changes(
                                base.content, blueprint_version.content
                            ).items()
                        }
                else:
                    for key in ("scope_plan", "reuse_history", "scene_changes"):
                        if key in production_run.input_state["draft_branch"]:
                            branch_input[key] = production_run.input_state["draft_branch"][key]
                expected_input["draft_branch"] = branch_input
            if production_run is not None:
                if "producer_review_version" in production_run.input_state:
                    expected_input["producer_review_version"] = production_run.input_state[
                        "producer_review_version"
                    ]
                if frozen := production_run.input_state.get("producer_plan_directions"):
                    expected_input["producer_plan_directions"] = frozen
            elif expected_input.get("execution_kind") == "interactive":
                if directions := frozen_plan(
                    session, blueprint_version, blueprint_run.input_state.get("draft_branch", {})
                ):
                    expected_input["producer_plan_directions"] = directions
                if "producer_plan_directions" in expected_input or expected_input.get(
                    "draft_branch"
                ):
                    expected_input["producer_review_version"] = 1
            if production_run is None:
                production_run = WorkflowRun(
                    id=production_run_id,
                    project_id=blueprint_run.project_id,
                    conversation_id=blueprint_run.conversation_id,
                    parent_workflow_run_id=blueprint_run_id,
                    workflow_name=SCENE_PRODUCTION_WORKFLOW_NAME,
                    graph_version=SCENE_PRODUCTION_GRAPH_VERSION,
                    status=RunStatus.PENDING,
                    input_state=expected_input,
                    budget=budget.to_data(),
                )
                session.add(production_run)
                name_observations = blueprint_name_observations(blueprint)
                if name_observations:
                    _add_event(
                        session,
                        production_run_id,
                        "workflow.blueprint.integrity_observed",
                        {
                            "approved_blueprint_version_id": str(approved_blueprint.version_id),
                            "observations": [item.to_data() for item in name_observations],
                            "registered_locations": [
                                {"id": location.id, "name": location.name}
                                for location in blueprint.locations
                            ],
                        },
                        source="handoff",
                    )
            elif (
                production_run.project_id != blueprint_run.project_id
                or (
                    not rewrite_run_id and production_run.parent_workflow_run_id != blueprint_run_id
                )
                or production_run.workflow_name != SCENE_PRODUCTION_WORKFLOW_NAME
                or production_run.graph_version != SCENE_PRODUCTION_GRAPH_VERSION
                or production_run.input_state != expected_input
            ):
                raise SceneProductionWorkflowRunError(
                    "persisted production lineage conflicts with the approved handoff"
                )
            session.flush()
            assignment = (
                expected_input.get("producer_rewrite") or expected_input.get("draft_branch") or {}
            )
            if isinstance(assignment, dict) and assignment.get("scope_plan"):
                provisional = _scoped_units(session, production_run, provisional, assignment)
            return provisional

    def _fail_handoff(
        self,
        blueprint_run_id: UUID,
        approved_blueprint: ArtifactReference,
        error: Exception,
    ) -> None:
        """Persist a terminal child so one bad handoff cannot starve the worker."""
        safe_message = active_secret_guard().redact_text(str(error))[:2_000]
        production_run_id = uuid5(
            blueprint_run_id,
            "agentic-scene-production-workflow",
        )
        with self._session_factory.begin() as session:
            blueprint_run = _require_run(session, blueprint_run_id)
            production_run = session.get(WorkflowRun, production_run_id)
            if production_run is not None and production_run.status is RunStatus.SUCCEEDED:
                return
            if production_run is None:
                production_run = WorkflowRun(
                    id=production_run_id,
                    project_id=blueprint_run.project_id,
                    conversation_id=blueprint_run.conversation_id,
                    parent_workflow_run_id=blueprint_run_id,
                    workflow_name=SCENE_PRODUCTION_WORKFLOW_NAME,
                    graph_version=SCENE_PRODUCTION_GRAPH_VERSION,
                    status=RunStatus.FAILED,
                    input_state={
                        "blueprint_workflow_run_id": str(blueprint_run_id),
                        "approved_blueprint_version_id": str(approved_blueprint.version_id),
                        "execution_kind": blueprint_run.input_state.get(
                            "execution_kind",
                            "unknown",
                        ),
                    },
                    budget=RunBudget(
                        max_graph_steps=MAX_PRODUCTION_GRAPH_STEPS,
                    ).to_data(),
                )
                session.add(production_run)
            production_run.status = RunStatus.FAILED
            finish_active_interval(production_run)
            production_run.pause_reason = None
            production_run.current_node = "handoff"
            production_run.completed_at = datetime.now(UTC)
            production_run.error_code = "production_handoff_failed"
            production_run.error_message = safe_message
            _add_event(
                session,
                production_run_id,
                "workflow.failed",
                {
                    "error_code": "production_handoff_failed",
                    "node": "handoff",
                },
                source="handoff",
            )

    def _run_configuration(
        self,
        workflow_run_id: UUID,
    ) -> tuple[int, RunStatus]:
        with self._session_factory() as session:
            run = _require_run(session, workflow_run_id)
            if (
                run.workflow_name != SCENE_PRODUCTION_WORKFLOW_NAME
                or run.graph_version != SCENE_PRODUCTION_GRAPH_VERSION
            ):
                raise SceneProductionWorkflowRunError(
                    "workflow run is not compatible with scene production"
                )
            max_steps = run.budget.get("max_graph_steps")
            if (
                not isinstance(max_steps, int)
                or isinstance(max_steps, bool)
                or not 1 <= max_steps <= MAX_PRODUCTION_GRAPH_STEPS
            ):
                raise SceneProductionWorkflowRunError("production max_graph_steps is invalid")
            return max_steps, run.status

    async def _sync_checkpoint(
        self,
        workflow_run_id: UUID,
        graph: ProductionCompiledGraph,
        config: RunnableConfig,
        *,
        snapshot: StateSnapshot | None = None,
    ) -> str:
        current = snapshot or await graph.aget_state(config)
        checkpoint_id = _checkpoint_id(current)
        with self._session_factory.begin() as session:
            _require_run(session, workflow_run_id).checkpoint_id = checkpoint_id
        return checkpoint_id

    def _complete_run(
        self,
        workflow_run_id: UUID,
        result: SceneProductionResult,
    ) -> None:
        with self._session_factory.begin() as session:
            run = _require_run(session, workflow_run_id)
            if run.status is RunStatus.SUCCEEDED:
                return
            run.status = RunStatus.SUCCEEDED
            finish_active_interval(run)
            run.pause_reason = None
            run.completed_at = datetime.now(UTC)
            run.error_code = None
            run.error_message = None
            _add_event(
                session,
                workflow_run_id,
                "workflow.production.completed",
                {
                    "accepted_scene_version_ids": [
                        str(unit.artifact.version_id) for unit in result.accepted_units
                    ],
                    "final_story_bible_version_id": str(result.final_story_bible.version_id),
                },
                source=ProductionNode.ACCEPT.value,
            )

    def _recover_interrupted_run(self, workflow_run_id: UUID) -> None:
        with self._session_factory.begin() as session:
            run = _require_run(session, workflow_run_id)
            interrupted = reconcile_interrupted_invocations(session, workflow_run_id)
            abandon_active_interval(run)
            run.status = RunStatus.PENDING
            _add_event(
                session,
                workflow_run_id,
                "workflow.execution.recovered",
                {
                    "node": run.current_node,
                    "interrupted_invocation_ids": [str(value) for value in interrupted],
                },
                source="system",
            )

    def _fail_run(self, workflow_run_id: UUID, error: Exception) -> None:
        safe_message = active_secret_guard().redact_text(str(error))[:2_000]
        error_code = (
            error.error_code
            if isinstance(error, (ContinuityRevisionLimitError, CritiqueRevisionLimitError))
            else "workflow_execution_failed"
        )
        with self._session_factory.begin() as session:
            run = _require_run(session, workflow_run_id)
            run.status = RunStatus.FAILED
            finish_active_interval(run)
            run.pause_reason = None
            run.error_code = error_code
            run.error_message = safe_message
            _add_event(
                session,
                workflow_run_id,
                "workflow.failed",
                {
                    "error_code": error_code,
                    "node": run.current_node,
                },
                source=run.current_node,
            )

    def _require_open(
        self,
    ) -> tuple[ProductionCompiledGraph, AsyncSqliteSaver]:
        if self._graph is None or self._checkpointer is None:
            raise RuntimeError("SceneProductionService must be used as an async context manager")
        return self._graph, self._checkpointer


def _scoped_units(
    session: Session, run: WorkflowRun, production: SceneProductionInput, frozen: dict[str, Any]
) -> SceneProductionInput:
    scope = ScopePreview.model_validate(frozen["scope_plan"])
    units = []
    for unit, row in zip(production.units, scope.scenes, strict=True):
        if unit.unit_id != row.scene_id or unit.unit_number != row.scene_number:
            raise SceneProductionWorkflowRunError(
                "The saved scope does not match the production plan."
            )
        if row.action == "rewrite":
            units.append(unit)
            continue
        source = (
            session.get(ArtifactVersion, row.source_version_id) if row.source_version_id else None
        )
        if (
            not source
            or str(source.id) != frozen["source_scenes"].get(unit.unit_id)
            or source.artifact.project_id != run.project_id
            or source.artifact.artifact_type != "scene_draft"
            or source.content.get("scene_id") != unit.unit_id
            or source.content.get("scene_number") != unit.unit_number
        ):
            raise SceneProductionWorkflowRunError(
                "The pinned source scene does not match this assignment."
            )
        history = []
        if row.action == "carry":
            for version_id in frozen["reuse_history"][unit.unit_id]:
                v = session.get_one(ArtifactVersion, UUID(version_id))
                if v.artifact.project_id != run.project_id:
                    raise SceneProductionWorkflowRunError(
                        "The accepted scene history belongs to another story."
                    )
                history.append(_reference(v))
            if len(history) != 5:
                raise SceneProductionWorkflowRunError("The scene's accepted history is incomplete.")
        elif source.content["revision_number"] != 0:
            # Repair rounds are local to the new production. Preserve the original version
            # and pin a byte-identical prose copy at round zero for the existing reviewers.
            copy_id = review_copy_id(run.id, source.id)
            copy = session.get(ArtifactVersion, copy_id)
            content = {**source.content, "revision_number": 0}
            if copy is None:
                latest = session.scalar(
                    select(func.max(ArtifactVersion.version_number)).where(
                        ArtifactVersion.artifact_id == source.artifact_id
                    )
                )
                copy = ArtifactVersion(
                    id=copy_id,
                    artifact=source.artifact,
                    parent_version_id=source.id,
                    schema_version=source.schema_version,
                    version_number=(latest or 0) + 1,
                    content=content,
                    content_sha256=canonical_sha256(content),
                    change_summary="Unchanged source prose for continuity review.",
                )
                session.add(copy)
                session.flush()
            elif (
                copy.parent_version_id != source.id
                or copy.content != content
                or copy.artifact_id != source.artifact_id
            ):
                raise SceneProductionWorkflowRunError("The review copy does not match its source.")
            source = copy
        units.append(
            replace(unit, source_draft=_reference(source), accepted_history=tuple(history))
        )
    return replace(production, units=tuple(units))


def _materialize_schema_artifact(
    session: Session,
    *,
    project_id: UUID,
    artifact_key: str,
    kind: ArtifactKind,
    title: str,
    content: ScenePlan | StoryBible,
    summary: str,
    source_blueprint_version_id: UUID,
) -> ArtifactReference:
    payload = content.model_dump(mode="json")
    payload_sha256 = canonical_sha256(payload)
    initial_version_id = uuid5(project_id, f"{artifact_key}:version:1")
    artifact = session.scalar(
        select(Artifact)
        .where(
            Artifact.project_id == project_id,
            Artifact.artifact_key == artifact_key,
        )
        .options(joinedload(Artifact.versions))
    )
    if artifact is None:
        artifact = Artifact(
            project_id=project_id,
            artifact_key=artifact_key,
            artifact_type=kind.value,
            title=title[:200],
            status=ArtifactStatus.APPROVED,
        )
        version = ArtifactVersion(
            id=initial_version_id,
            artifact=artifact,
            version_number=1,
            schema_version="1",
            content=payload,
            content_sha256=payload_sha256,
            change_summary=summary,
        )
        session.add_all((artifact, version))
        session.flush()
        return _reference(version)
    if artifact.artifact_type != kind.value:
        raise SceneProductionWorkflowRunError(
            f"deterministic handoff artifact {artifact_key!r} has conflicting lineage"
        )
    existing_version = next(
        (
            candidate
            for candidate in artifact.versions
            if candidate.content == payload and candidate.content_sha256 == payload_sha256
        ),
        None,
    )
    if existing_version is not None:
        artifact.status = ArtifactStatus.APPROVED
        return _reference(existing_version)
    parent = max(artifact.versions, key=lambda candidate: candidate.version_number)
    version_id = uuid5(
        source_blueprint_version_id,
        f"{artifact_key}:deterministic-handoff",
    )
    conflicting_version = next(
        (candidate for candidate in artifact.versions if candidate.id == version_id),
        None,
    )
    if conflicting_version is not None:
        raise SceneProductionWorkflowRunError(
            f"deterministic handoff artifact {artifact_key!r} has conflicting lineage"
        )
    version = ArtifactVersion(
        id=version_id,
        artifact=artifact,
        version_number=parent.version_number + 1,
        parent_version_id=parent.id,
        schema_version="1",
        content=payload,
        content_sha256=payload_sha256,
        change_summary=summary,
    )
    artifact.title = title[:200]
    artifact.status = ArtifactStatus.APPROVED
    session.add(version)
    session.flush()
    return _reference(version)


def _maximum_production_model_calls(production: SceneProductionInput) -> int:
    """Reserve writer, critic, continuity, and Bible calls for every bounded attempt."""
    attempts = 1 + production.maximum_revision_cycles
    # Reserve one focused adjudication per scene, including its one structural retry.
    return len(production.units) * (attempts * 3 + 1 + 2)


def _matching_character_reference(
    session: Session,
    project_id: UUID,
    character: Character,
    pinned: ArtifactVersion | None = None,
) -> ArtifactReference:
    if pinned is not None:
        if pinned.artifact.project_id != project_id or pinned.content != character.model_dump(
            mode="json"
        ):
            raise SceneProductionWorkflowRunError("approved Blueprint changed its pinned character")
        return _reference(pinned)
    artifact = session.scalar(
        select(Artifact)
        .where(
            Artifact.project_id == project_id,
            Artifact.artifact_key == f"character_{character.id}",
            Artifact.artifact_type == ArtifactKind.CHARACTER.value,
        )
        .options(joinedload(Artifact.versions))
    )
    expected = character.model_dump(mode="json")
    if artifact is None:
        raise SceneProductionWorkflowRunError(
            f"approved Blueprint character {character.id!r} has no specialist artifact"
        )
    matching_versions = [
        candidate for candidate in artifact.versions if candidate.content == expected
    ]
    version = (
        max(matching_versions, key=lambda candidate: candidate.version_number)
        if matching_versions
        else None
    )
    if version is None:
        raise SceneProductionWorkflowRunError(
            f"approved Blueprint character {character.id!r} changed its specialist artifact"
        )
    return _reference(version)


def _load_version(
    session: Session,
    reference: ArtifactReference,
    *,
    project_id: UUID,
) -> ArtifactVersion:
    version = session.scalar(
        select(ArtifactVersion)
        .where(ArtifactVersion.id == reference.version_id)
        .options(
            joinedload(ArtifactVersion.artifact),
            joinedload(ArtifactVersion.created_by_invocation),
        )
    )
    if (
        version is None
        or version.artifact.project_id != project_id
        or version.artifact.artifact_key != reference.artifact_key
        or version.artifact.artifact_type != reference.kind.value
        or version.schema_version != reference.schema_version
    ):
        raise SceneProductionWorkflowRunError("approved Blueprint artifact lineage is invalid")
    return version


def _graph_config(workflow_run_id: UUID, max_steps: int) -> RunnableConfig:
    return {
        "configurable": {"thread_id": str(workflow_run_id)},
        "recursion_limit": max_steps,
    }


def _snapshot_state(snapshot: StateSnapshot) -> ProductionGraphState:
    if not isinstance(snapshot.values, dict):
        raise SceneProductionWorkflowRunError("LangGraph production checkpoint state is invalid")
    return cast(ProductionGraphState, snapshot.values)


def _checkpoint_id(snapshot: StateSnapshot) -> str:
    configurable = snapshot.config.get("configurable", {})
    checkpoint_id = configurable.get("checkpoint_id")
    if not isinstance(checkpoint_id, str) or not checkpoint_id:
        raise SceneProductionWorkflowRunError(
            "LangGraph did not persist a production checkpoint ID"
        )
    return checkpoint_id


def _require_run(session: Session, workflow_run_id: UUID) -> WorkflowRun:
    run = session.get(WorkflowRun, workflow_run_id)
    if run is None:
        raise SceneProductionWorkflowRunError(f"unknown workflow run {workflow_run_id}")
    return run


def _reference(version: ArtifactVersion) -> ArtifactReference:
    return ArtifactReference(
        kind=ArtifactKind(version.artifact.artifact_type),
        artifact_key=version.artifact.artifact_key,
        version_id=version.id,
        schema_version=version.schema_version,
    )


def _add_event(
    session: Session,
    workflow_run_id: UUID,
    event_type: str,
    payload: dict[str, Any],
    *,
    source: str | None,
) -> None:
    session.add(
        WorkflowEvent(
            workflow_run_id=workflow_run_id,
            event_type=event_type,
            source=source,
            schema_version="1",
            payload=payload,
        )
    )


def _artifact_payload(reference: ArtifactReference) -> dict[str, str]:
    return {
        "artifact_kind": reference.kind.value,
        "artifact_key": reference.artifact_key,
        "artifact_version_id": str(reference.version_id),
        "schema_version": reference.schema_version,
    }


def _mapping_input(value: dict[str, Any], key: str) -> dict[str, object]:
    result = value.get(key)
    if not isinstance(result, dict):
        raise SceneProductionWorkflowRunError(f"Blueprint workflow input {key!r} must be an object")
    return cast(dict[str, object], result)


def _text_input(value: dict[str, Any], key: str) -> str:
    result = value.get(key)
    if not isinstance(result, str) or not result:
        raise SceneProductionWorkflowRunError(f"Blueprint workflow input {key!r} must be text")
    return result


def _uuid_input(value: dict[str, Any], key: str) -> UUID:
    try:
        return UUID(_text_input(value, key))
    except ValueError as error:
        raise SceneProductionWorkflowRunError(
            f"Blueprint workflow input {key!r} must be a UUID"
        ) from error


def _integer_input(value: dict[str, Any], key: str) -> int:
    result = value.get(key)
    if not isinstance(result, int) or isinstance(result, bool):
        raise SceneProductionWorkflowRunError(
            f"Blueprint workflow input {key!r} must be an integer"
        )
    return result


# Preserve the public name used by the frozen evaluation harness.
BenchmarkSceneProductionService = SceneProductionService
