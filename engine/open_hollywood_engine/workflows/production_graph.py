"""LangGraph adapter for bounded scene-by-scene prose production."""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable, Mapping
from decimal import Decimal
from typing import Any, NotRequired, TypedDict, cast
from uuid import UUID

from langchain_core.runnables import Runnable, RunnableLambda
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import RetryPolicy

from open_hollywood_engine.artifacts import (
    ArtifactKind,
    ContinuityCategory,
    ContinuityFindingBasis,
    ContinuityReport,
    CritiqueSeverity,
    CritiqueVerdict,
    StoryBibleInvariantError,
    validate_story_bible_transition,
)
from open_hollywood_engine.models.contracts import ModelCallBudget
from open_hollywood_engine.workflows.contracts import ArtifactReference
from open_hollywood_engine.workflows.dialogue_contracts import (
    DialogueSceneInput,
    DialogueSubgraphExecutor,
)
from open_hollywood_engine.workflows.dialogue_graph import (
    DialogueArtifactReferenceState,
    DialogueGraphState,
    build_dialogue_subgraph,
    dialogue_result_from_state,
    initial_dialogue_state,
)
from open_hollywood_engine.workflows.production_contracts import (
    ADJUDICABLE_CRITIC_CATEGORIES,
    PRODUCTION_NODE_DEFINITIONS,
    AcceptedProductionUnit,
    ContinuityCheckResult,
    ContinuityCheckTask,
    ContinuityRevisionLimitError,
    CritiqueRevisionLimitError,
    DialogueIntegrationTask,
    DialoguePassConfiguration,
    NullSceneProductionWorkflowObserver,
    ProductionCharacterReference,
    ProductionNode,
    ProductionUnitInput,
    RetryableSceneProductionError,
    SceneCritiqueResult,
    SceneCritiqueTask,
    SceneDraftResult,
    SceneProductionExecutor,
    SceneProductionInput,
    SceneProductionResult,
    SceneProductionStateError,
    SceneProductionWorkflowObserver,
    SceneWritingTask,
    StoryBibleUpdateResult,
    StoryBibleUpdateTask,
    UnitAcceptanceReason,
)


class ProductionCharacterState(TypedDict):
    """Checkpoint-safe character identity and artifact reference."""

    character_id: str
    artifact: DialogueArtifactReferenceState


class DialoguePassConfigurationState(TypedDict):
    """JSON-safe configuration for one optional dialogue pass."""

    character_ids: list[str]
    ending_options: list[str]
    minimum_rounds: int
    maximum_rounds: int


class ProductionUnitState(TypedDict):
    """Checkpoint-safe planned production unit."""

    unit_id: str
    unit_number: int
    plan: DialogueArtifactReferenceState
    characters: list[ProductionCharacterState]
    context_artifacts: list[DialogueArtifactReferenceState]
    dialogue_pass: DialoguePassConfigurationState | None
    source_draft: NotRequired[DialogueArtifactReferenceState]
    accepted_history: NotRequired[list[DialogueArtifactReferenceState]]


class AcceptedProductionUnitState(TypedDict):
    """JSON-safe canonical-unit result."""

    unit_id: str
    unit_number: int
    artifact: DialogueArtifactReferenceState
    critique_artifact: DialogueArtifactReferenceState
    continuity_artifact: DialogueArtifactReferenceState
    story_bible_update_artifact: DialogueArtifactReferenceState
    story_bible_artifact: DialogueArtifactReferenceState
    revision_cycles_used: int
    dialogue_runs: int
    acceptance_reason: str


class ProductionGraphState(DialogueGraphState, total=False):
    """Reference-only coordination state for the production parent graph."""

    approved_blueprint: DialogueArtifactReferenceState
    initial_story_bible: DialogueArtifactReferenceState
    current_story_bible_artifact: DialogueArtifactReferenceState
    production_units: list[ProductionUnitState]
    global_context_artifacts: list[DialogueArtifactReferenceState]
    production_max_input_tokens: int
    production_max_output_tokens: int
    production_max_cost_usd: str
    production_prompt_template_version: str
    maximum_revision_cycles: int
    current_unit_index: int
    current_revision_number: int
    current_draft_artifact: DialogueArtifactReferenceState | None
    current_critique_artifact: DialogueArtifactReferenceState | None
    current_continuity_artifact: DialogueArtifactReferenceState | None
    pending_continuity_artifact: DialogueArtifactReferenceState | None
    current_story_bible_update_artifact: DialogueArtifactReferenceState | None
    current_dialogue_runs: int
    current_acceptance_reason: str | None
    critique_requires_revision: bool
    critique_adjudicable_issue_count: int
    critique_blocking_issue_count: int
    critique_blocking_issue_indexes: list[int]
    revision_scheduled: bool
    adjudication_required: bool
    adjudication_completed: bool
    draft_artifacts: list[DialogueArtifactReferenceState]
    critique_artifacts: list[DialogueArtifactReferenceState]
    continuity_artifacts: list[DialogueArtifactReferenceState]
    current_continuity_history: list[DialogueArtifactReferenceState]
    story_bible_update_artifacts: list[DialogueArtifactReferenceState]
    story_bible_artifacts: list[DialogueArtifactReferenceState]
    accepted_units: list[AcceptedProductionUnitState]
    production_complete: bool


type ProductionCompiledGraph = CompiledStateGraph[
    ProductionGraphState,
    None,
    ProductionGraphState,
    ProductionGraphState,
]
type ProductionNodeCallable = Callable[
    [ProductionGraphState],
    Awaitable[dict[str, Any]],
]


def initial_production_state(production: SceneProductionInput) -> ProductionGraphState:
    """Create JSON-safe input for one approved-blueprint production run."""
    return {
        "workflow_run_id": str(production.workflow_run_id),
        "model_profile_id": str(production.model_profile_id),
        "approved_blueprint": _artifact_to_state(production.approved_blueprint),
        "initial_story_bible": _artifact_to_state(production.initial_story_bible),
        "current_story_bible_artifact": _artifact_to_state(production.initial_story_bible),
        "production_units": [_unit_to_state(unit) for unit in production.units],
        "global_context_artifacts": [
            _artifact_to_state(reference) for reference in production.global_context_artifacts
        ],
        "production_max_input_tokens": production.call_budget.max_input_tokens,
        "production_max_output_tokens": production.call_budget.max_output_tokens,
        "production_max_cost_usd": str(production.call_budget.max_cost_usd),
        "production_prompt_template_version": production.prompt_template_version,
        "maximum_revision_cycles": production.maximum_revision_cycles,
        "current_unit_index": 0,
        "current_revision_number": 0,
        "current_dialogue_runs": 0,
        "current_acceptance_reason": None,
        "critique_requires_revision": False,
        "critique_blocking_issue_count": 0,
        "critique_adjudicable_issue_count": 0,
        "critique_blocking_issue_indexes": [],
        "pending_continuity_artifact": None,
        "revision_scheduled": False,
        "adjudication_required": False,
        "adjudication_completed": False,
        "draft_artifacts": [],
        "critique_artifacts": [],
        "continuity_artifacts": [],
        "current_continuity_history": [],
        "story_bible_update_artifacts": [],
        "story_bible_artifacts": [_artifact_to_state(production.initial_story_bible)],
        "accepted_units": [],
        "production_complete": False,
    }


def production_result_from_state(
    state: ProductionGraphState,
) -> SceneProductionResult:
    """Rehydrate the reference-only result of a completed production run."""
    if state.get("production_complete") is not True:
        raise SceneProductionStateError("production checkpoint is not complete")
    production = _production_from_state(state)
    accepted = tuple(_accepted_from_state(item) for item in state.get("accepted_units", []))
    if len(accepted) != len(production.units):
        raise SceneProductionStateError(
            "completed production checkpoint has missing accepted units"
        )
    try:
        return SceneProductionResult(
            workflow_run_id=production.workflow_run_id,
            accepted_units=accepted,
            final_story_bible=_required_current_artifact(
                state,
                "current_story_bible_artifact",
            ),
        )
    except ValueError as error:
        raise SceneProductionStateError(
            "completed production checkpoint has an invalid canonical result"
        ) from error


def build_scene_production_graph(
    executor: SceneProductionExecutor,
    dialogue_executor: DialogueSubgraphExecutor,
    *,
    checkpointer: BaseCheckpointSaver[Any] | None = None,
    observer: SceneProductionWorkflowObserver | None = None,
) -> ProductionCompiledGraph:
    """Compile the fixed writer → critic + continuity → bounded-revision loop."""
    lifecycle = observer or NullSceneProductionWorkflowObserver()
    builder = StateGraph(ProductionGraphState)
    builder.add_node(
        ProductionNode.DRAFT.value,
        _runnable(_draft_node(executor, lifecycle)),
        **_node_policy(ProductionNode.DRAFT),
    )
    builder.add_node(
        ProductionNode.DIALOGUE_PASS.value,
        build_dialogue_subgraph(dialogue_executor),
    )
    builder.add_node(
        ProductionNode.DIALOGUE_INTEGRATION.value,
        _runnable(_dialogue_integration_node(executor, lifecycle)),
        **_node_policy(ProductionNode.DIALOGUE_INTEGRATION),
    )
    builder.add_node(
        ProductionNode.CRITIQUE.value,
        _runnable(_critique_node(executor, lifecycle)),
        **_node_policy(ProductionNode.CRITIQUE),
    )
    builder.add_node(
        ProductionNode.CONTINUITY.value,
        _runnable(_continuity_node(executor, lifecycle)),
        **_node_policy(ProductionNode.CONTINUITY),
    )
    builder.add_node(
        ProductionNode.CRITIC_ADJUDICATION.value,
        _runnable(_critic_adjudication_node(executor, lifecycle)),
        **_node_policy(ProductionNode.CRITIC_ADJUDICATION),
    )
    builder.add_node(
        ProductionNode.CONTINUITY_ADJUDICATION.value,
        _runnable(_adjudication_node(executor, lifecycle)),
        **_node_policy(ProductionNode.CONTINUITY_ADJUDICATION),
    )
    builder.add_node(
        ProductionNode.STORY_BIBLE_UPDATE.value,
        _runnable(_story_bible_update_node(executor, lifecycle)),
        **_node_policy(ProductionNode.STORY_BIBLE_UPDATE),
    )
    builder.add_node(
        ProductionNode.ACCEPT.value,
        _runnable(_accept_node(lifecycle)),
        **_node_policy(ProductionNode.ACCEPT),
    )

    async def reuse(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        unit = _current_unit(state, production)
        await lifecycle.node_started(production.workflow_run_id, ProductionNode.REUSE)
        if unit.source_draft is None or state.get("current_revision_number") != 0:
            raise SceneProductionStateError("No source scene is pinned for this assignment.")
        draft = _artifact_to_state(unit.source_draft)
        update: dict[str, Any] = {
            "current_draft_artifact": draft,
            "draft_artifacts": [*state.get("draft_artifacts", []), draft],
        }
        if unit.accepted_history:
            before, critique, report, delta, bible = unit.accepted_history
            if before != _required_current_artifact(state, "current_story_bible_artifact"):
                raise SceneProductionStateError(
                    "The accepted scene history diverges from this draft."
                )
            update.update(
                current_critique_artifact=_artifact_to_state(critique),
                current_continuity_artifact=_artifact_to_state(report),
                current_story_bible_update_artifact=_artifact_to_state(delta),
                current_story_bible_artifact=_artifact_to_state(bible),
                story_bible_artifacts=[
                    *state.get("story_bible_artifacts", []),
                    _artifact_to_state(bible),
                ],
                current_acceptance_reason=UnitAcceptanceReason.CARRIED_FORWARD.value,
            )
        await lifecycle.node_completed(
            production.workflow_run_id, ProductionNode.REUSE, (unit.source_draft,)
        )
        return update

    builder.add_node(
        ProductionNode.REUSE.value, _runnable(reuse), **_node_policy(ProductionNode.REUSE)
    )
    builder.add_conditional_edges(
        START,
        _route_after_acceptance,
        {"next": ProductionNode.DRAFT.value, "reuse": ProductionNode.REUSE.value, "complete": END},
    )
    builder.add_conditional_edges(
        ProductionNode.REUSE.value,
        lambda state: (
            "accept"
            if state.get("current_acceptance_reason") == UnitAcceptanceReason.CARRIED_FORWARD
            else "check"
        ),
        {"accept": ProductionNode.ACCEPT.value, "check": ProductionNode.CRITIQUE.value},
    )
    builder.add_conditional_edges(
        ProductionNode.DRAFT.value,
        _route_after_draft,
        {
            "dialogue": ProductionNode.DIALOGUE_PASS.value,
            "critique": ProductionNode.CRITIQUE.value,
        },
    )
    builder.add_edge(
        ProductionNode.DIALOGUE_PASS.value,
        ProductionNode.DIALOGUE_INTEGRATION.value,
    )
    builder.add_edge(
        ProductionNode.DIALOGUE_INTEGRATION.value,
        ProductionNode.CRITIQUE.value,
    )
    builder.add_edge(
        ProductionNode.CRITIQUE.value,
        ProductionNode.CONTINUITY.value,
    )
    builder.add_conditional_edges(
        ProductionNode.CONTINUITY.value,
        _route_after_continuity,
        {
            "revise": ProductionNode.DRAFT.value,
            "update": ProductionNode.STORY_BIBLE_UPDATE.value,
            "adjudicate": ProductionNode.CONTINUITY_ADJUDICATION.value,
            "adjudicate_critic": ProductionNode.CRITIC_ADJUDICATION.value,
        },
    )
    builder.add_edge(
        ProductionNode.CRITIC_ADJUDICATION.value,
        ProductionNode.STORY_BIBLE_UPDATE.value,
    )
    builder.add_edge(
        ProductionNode.CONTINUITY_ADJUDICATION.value,
        ProductionNode.STORY_BIBLE_UPDATE.value,
    )
    builder.add_edge(
        ProductionNode.STORY_BIBLE_UPDATE.value,
        ProductionNode.ACCEPT.value,
    )
    builder.add_conditional_edges(
        ProductionNode.ACCEPT.value,
        _route_after_acceptance,
        {
            "next": ProductionNode.DRAFT.value,
            "reuse": ProductionNode.REUSE.value,
            "complete": END,
        },
    )
    return builder.compile(checkpointer=checkpointer)


def _draft_node(
    executor: SceneProductionExecutor,
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def draft(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        await observer.node_started(production.workflow_run_id, ProductionNode.DRAFT)
        unit = _current_unit(state, production)
        revision_number = _require_integer(state, "current_revision_number")
        accepted = _accepted_artifacts(state)
        previous_draft = _optional_artifact_from_state(state.get("current_draft_artifact"))
        previous_critique = _optional_artifact_from_state(state.get("current_critique_artifact"))
        current_continuity = _optional_artifact_from_state(state.get("current_continuity_artifact"))
        pending_continuity = _optional_artifact_from_state(state.get("pending_continuity_artifact"))
        if (
            current_continuity is not None
            and pending_continuity is not None
            and current_continuity != pending_continuity
        ):
            raise SceneProductionStateError(
                "scene revision has conflicting continuity feedback artifacts"
            )
        previous_continuity = current_continuity or pending_continuity
        if revision_number == 0:
            previous_draft = None
            previous_critique = None
            previous_continuity = None
        elif previous_draft is None or previous_critique is None:
            raise SceneProductionStateError(
                "scene revision requires the previous draft and critique"
            )
        task = SceneWritingTask(
            production=production,
            unit=unit,
            accepted_units=accepted,
            story_bible=_required_current_artifact(
                state,
                "current_story_bible_artifact",
            ),
            revision_number=revision_number,
            previous_draft=previous_draft,
            previous_critique=previous_critique,
            critique_history=_current_critique_history(state, revision_number),
            previous_continuity=previous_continuity,
        )
        result = await executor.write(task)
        _validate_draft(task.unit, revision_number, result, _all_inputs(task))
        await observer.node_completed(
            production.workflow_run_id,
            ProductionNode.DRAFT,
            (result.artifact,),
        )
        draft_state = _artifact_to_state(result.artifact)
        update: dict[str, Any] = {
            "current_draft_artifact": draft_state,
            # A blocking report is revision feedback for exactly one subsequent
            # continuity re-check. Keep it pending through any intervening
            # critic-only revision, while clearing the report accepted by the
            # prior continuity node so it cannot be mistaken for a fresh pass.
            "current_continuity_artifact": None,
            "pending_continuity_artifact": (
                _artifact_to_state(previous_continuity) if previous_continuity is not None else None
            ),
            "draft_artifacts": [*state.get("draft_artifacts", []), draft_state],
        }
        if unit.dialogue_pass is not None:
            dialogue_scene = _dialogue_scene_input(
                production,
                unit,
                result.artifact,
                accepted,
                task.story_bible,
            )
            update.update(initial_dialogue_state(dialogue_scene))
        return update

    return draft


def _dialogue_integration_node(
    executor: SceneProductionExecutor,
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def integrate(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        await observer.node_started(
            production.workflow_run_id,
            ProductionNode.DIALOGUE_INTEGRATION,
        )
        unit = _current_unit(state, production)
        if unit.dialogue_pass is None:
            raise SceneProductionStateError(
                "dialogue integration requires a configured dialogue pass"
            )
        source_draft = _required_current_artifact(
            state,
            "current_draft_artifact",
        )
        dialogue = dialogue_result_from_state(state)
        revision_number = _require_integer(state, "current_revision_number")
        task = DialogueIntegrationTask(
            production=production,
            unit=unit,
            source_draft=source_draft,
            dialogue=dialogue,
            revision_number=revision_number,
        )
        result = await executor.integrate_dialogue(task)
        dialogue_outputs = (
            dialogue.briefing_artifact,
            *dialogue.dialogue_turn_artifacts,
            *dialogue.evaluation_artifacts,
        )
        _validate_draft(
            unit,
            revision_number,
            result,
            (source_draft, *dialogue_outputs),
        )
        await observer.node_completed(
            production.workflow_run_id,
            ProductionNode.DIALOGUE_INTEGRATION,
            (result.artifact,),
        )
        integrated_state = _artifact_to_state(result.artifact)
        return {
            "current_draft_artifact": integrated_state,
            "current_dialogue_runs": _require_integer(
                state,
                "current_dialogue_runs",
            )
            + 1,
            "draft_artifacts": [
                *state.get("draft_artifacts", []),
                integrated_state,
            ],
        }

    return integrate


def _critique_node(
    executor: SceneProductionExecutor,
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def critique(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        await observer.node_started(production.workflow_run_id, ProductionNode.CRITIQUE)
        unit = _current_unit(state, production)
        revision_number = _require_integer(state, "current_revision_number")
        draft = _required_current_artifact(state, "current_draft_artifact")
        task = SceneCritiqueTask(
            production=production,
            unit=unit,
            draft=draft,
            accepted_units=_accepted_artifacts(state),
            story_bible=_required_current_artifact(
                state,
                "current_story_bible_artifact",
            ),
            revision_number=revision_number,
            critique_history=_current_critique_history(state, revision_number),
        )
        result = await executor.critique(task)
        _validate_critique(task, result)
        await observer.node_completed(
            production.workflow_run_id,
            ProductionNode.CRITIQUE,
            (result.artifact,),
        )
        critique_state = _artifact_to_state(result.artifact)
        update: dict[str, Any] = {
            "current_critique_artifact": critique_state,
            "current_acceptance_reason": None,
            "critique_requires_revision": (result.critique.verdict is not CritiqueVerdict.PASS),
            "critique_adjudicable_issue_count": sum(
                issue.severity is CritiqueSeverity.BLOCKING
                and issue.category in ADJUDICABLE_CRITIC_CATEGORIES
                for issue in result.critique.issues
            ),
            "critique_blocking_issue_count": sum(
                issue.severity is CritiqueSeverity.BLOCKING for issue in result.critique.issues
            ),
            "critique_blocking_issue_indexes": [
                index
                for index, issue in enumerate(result.critique.issues)
                if issue.severity is CritiqueSeverity.BLOCKING
            ],
            "revision_scheduled": False,
            "critique_artifacts": [
                *state.get("critique_artifacts", []),
                critique_state,
            ],
        }
        return update

    return critique


def _continuity_node(
    executor: SceneProductionExecutor,
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def continuity(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        await observer.node_started(production.workflow_run_id, ProductionNode.CONTINUITY)
        unit = _current_unit(state, production)
        revision_number = _require_integer(state, "current_revision_number")
        story_bible = _required_current_artifact(
            state,
            "current_story_bible_artifact",
        )
        draft = _required_current_artifact(state, "current_draft_artifact")
        task = ContinuityCheckTask(
            production=production,
            unit=unit,
            story_bible=story_bible,
            draft=draft,
            accepted_units=_accepted_artifacts(state),
            revision_number=revision_number,
            previous_continuity=_optional_artifact_from_state(
                state.get("pending_continuity_artifact")
            ),
            continuity_history=tuple(
                _artifact_from_state(reference)
                for reference in state.get("current_continuity_history", [])
            ),
        )
        result = await executor.check_continuity(task)
        _validate_continuity(task, result)
        await observer.node_completed(
            production.workflow_run_id,
            ProductionNode.CONTINUITY,
            (result.artifact,),
        )
        report_state = _artifact_to_state(result.artifact)
        update: dict[str, Any] = {
            "current_continuity_artifact": report_state,
            "pending_continuity_artifact": None,
            "revision_scheduled": False,
            "adjudication_required": False,
            "continuity_artifacts": [
                *state.get("continuity_artifacts", []),
                report_state,
            ],
            "current_continuity_history": [
                *state.get("current_continuity_history", []),
                report_state,
            ],
        }
        if _adjudication_status(state, production, revision_number, result.report) == "eligible":
            update["adjudication_required"] = True
            return update
        update.update(_review_disposition(state, production, unit, revision_number, result.report))
        return update

    return continuity


def _adjudication_status(
    state: ProductionGraphState,
    production: SceneProductionInput,
    revision_number: int,
    report: ContinuityReport,
) -> str:
    if state.get("adjudication_completed"):
        return "completed"
    if revision_number < production.maximum_revision_cycles:
        return "revision_budget_remaining"
    if state.get("critique_blocking_issue_count", 0) > 0:
        if report.has_blocking_findings:
            return "skipped_competing_review_blockers"
        if (
            revision_number > 0
            and state.get("critique_adjudicable_issue_count", 0)
            == (state["critique_blocking_issue_count"])
        ):
            return "eligible"
        return "skipped_hard_critic_blockers"
    if any(
        finding.blocks_approval
        and finding.basis is ContinuityFindingBasis.CONTRADICTION
        and finding.category is not ContinuityCategory.WORLD_RULE
        for finding in report.findings
    ):
        return "eligible"
    return "skipped_no_eligible_non_world_contradiction"


def _review_gate_diagnostic(
    state: ProductionGraphState,
    production: SceneProductionInput,
    revision_number: int,
    report: ContinuityReport,
) -> str:
    """No story text in failures/checkpoints; exact artifact and issue references suffice."""
    return json.dumps(
        {
            "adjudication": _adjudication_status(state, production, revision_number, report),
            "critique_blocking_issue_count": state.get("critique_blocking_issue_count", 0),
            "critique_artifact": state.get("current_critique_artifact"),
            "critique_issue_indexes": state.get("critique_blocking_issue_indexes", []),
            "continuity_blocking_finding_ids": [
                finding.id for finding in report.findings if finding.blocks_approval
            ],
        },
        separators=(",", ":"),
    )


def _review_disposition(
    state: ProductionGraphState,
    production: SceneProductionInput,
    unit: ProductionUnitInput,
    revision_number: int,
    report: ContinuityReport,
) -> dict[str, Any]:
    has_blockers = report.has_blocking_findings
    critique_requires_revision = state.get("critique_requires_revision") is True
    if has_blockers and revision_number >= production.maximum_revision_cycles:
        raise ContinuityRevisionLimitError(
            _continuity_terminal_failure_message(
                report,
                revision_number,
                review_gates=_review_gate_diagnostic(state, production, revision_number, report),
            )
        )
    if state.get("critique_blocking_issue_count", 0) > 0 and (
        revision_number >= production.maximum_revision_cycles
    ):
        raise CritiqueRevisionLimitError(
            "critique_revision_limit_reached: hard critique issues remain after "
            f"revision {revision_number}; scene_id={unit.unit_id}; "
            f"blocking_issue_count={state['critique_blocking_issue_count']}"
            + "; review_gates="
            + _review_gate_diagnostic(state, production, revision_number, report)
        )
    if (has_blockers or critique_requires_revision) and (
        revision_number < production.maximum_revision_cycles
    ):
        return {
            "current_revision_number": revision_number + 1,
            "current_acceptance_reason": None,
            "revision_scheduled": True,
        }
    return {
        "current_acceptance_reason": (
            UnitAcceptanceReason.REVISION_LIMIT_REACHED.value
            if critique_requires_revision
            else UnitAcceptanceReason.PASSED_RUBRIC.value
        )
    }


def _critic_adjudication_node(
    executor: SceneProductionExecutor,
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def adjudicate(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        unit = _current_unit(state, production)
        revision = _require_integer(state, "current_revision_number")
        if (
            state.get("adjudication_required") is not True
            or state.get("adjudication_completed")
            or revision < 1
            or revision != production.maximum_revision_cycles
            or not state.get("critique_blocking_issue_count")
            or state.get("critique_adjudicable_issue_count")
            != state["critique_blocking_issue_count"]
        ):
            raise SceneProductionStateError(
                "critic adjudication is only allowed at its terminal gate"
            )
        await observer.node_started(production.workflow_run_id, ProductionNode.CRITIC_ADJUDICATION)
        # The current report is already appended; the preceding N reviews are the repair history.
        history_state: ProductionGraphState = {
            **state,
            "critique_artifacts": state["critique_artifacts"][:-1],
        }
        task = SceneCritiqueTask(
            production=production,
            unit=unit,
            draft=_required_current_artifact(state, "current_draft_artifact"),
            accepted_units=_accepted_artifacts(state),
            story_bible=_required_current_artifact(state, "current_story_bible_artifact"),
            revision_number=revision,
            critique_history=_current_critique_history(history_state, revision),
            disputed_critique=_required_current_artifact(state, "current_critique_artifact"),
            continuity_report=_required_current_artifact(state, "current_continuity_artifact"),
        )
        result = await executor.critique(task)
        _validate_critique(task, result)
        await observer.node_completed(
            production.workflow_run_id, ProductionNode.CRITIC_ADJUDICATION, (result.artifact,)
        )
        reference = _artifact_to_state(result.artifact)
        blockers = [
            index
            for index, issue in enumerate(result.critique.issues)
            if issue.severity is CritiqueSeverity.BLOCKING
        ]
        if blockers:
            raise CritiqueRevisionLimitError(
                "critique_revision_limit_reached: hard critique issues remain after adjudication; "
                f"revision={revision}; scene_id={unit.unit_id}; "
                f"blocking_issue_count={len(blockers)}; "
                "review_gates="
                + json.dumps(
                    {
                        "adjudication": "completed",
                        "critique_artifact": reference,
                        "critique_issue_indexes": blockers,
                        "continuity_blocking_finding_ids": [],
                    },
                    separators=(",", ":"),
                )
            )
        requires_revision = result.critique.verdict is not CritiqueVerdict.PASS
        return {
            "current_critique_artifact": reference,
            "critique_artifacts": [*state["critique_artifacts"], reference],
            "critique_blocking_issue_count": 0,
            "critique_adjudicable_issue_count": 0,
            "critique_blocking_issue_indexes": [],
            "critique_requires_revision": requires_revision,
            "adjudication_required": False,
            "adjudication_completed": True,
            "revision_scheduled": False,
            "current_acceptance_reason": (
                UnitAcceptanceReason.REVISION_LIMIT_REACHED.value
                if requires_revision
                else UnitAcceptanceReason.PASSED_RUBRIC.value
            ),
        }

    return adjudicate


def _adjudication_node(
    executor: SceneProductionExecutor,
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def adjudicate(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        unit = _current_unit(state, production)
        revision = _require_integer(state, "current_revision_number")
        if (
            state.get("adjudication_completed")
            or state.get("adjudication_required") is not True
            or (revision != production.maximum_revision_cycles)
        ):
            raise SceneProductionStateError("adjudication is only allowed at the terminal gate")
        await observer.node_started(
            production.workflow_run_id, ProductionNode.CONTINUITY_ADJUDICATION
        )
        task = ContinuityCheckTask(
            production=production,
            unit=unit,
            story_bible=_required_current_artifact(state, "current_story_bible_artifact"),
            draft=_required_current_artifact(state, "current_draft_artifact"),
            accepted_units=_accepted_artifacts(state),
            revision_number=revision,
            previous_continuity=_required_current_artifact(state, "current_continuity_artifact"),
            continuity_history=tuple(
                _artifact_from_state(item) for item in state.get("current_continuity_history", [])
            ),
            adjudication=True,
        )
        result = await executor.check_continuity(task)
        _validate_continuity(task, result)
        await observer.node_completed(
            production.workflow_run_id, ProductionNode.CONTINUITY_ADJUDICATION, (result.artifact,)
        )
        report_state = _artifact_to_state(result.artifact)
        return {
            **_review_disposition(
                {**state, "adjudication_completed": True}, production, unit, revision, result.report
            ),
            "current_continuity_artifact": report_state,
            "adjudication_required": False,
            "adjudication_completed": True,
            "revision_scheduled": False,
            "continuity_artifacts": [*state.get("continuity_artifacts", []), report_state],
            "current_continuity_history": [
                *state.get("current_continuity_history", []),
                report_state,
            ],
        }

    return adjudicate


def _story_bible_update_node(
    executor: SceneProductionExecutor,
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def update_story_bible(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        await observer.node_started(
            production.workflow_run_id,
            ProductionNode.STORY_BIBLE_UPDATE,
        )
        unit = _current_unit(state, production)
        source_story_bible = _required_current_artifact(
            state,
            "current_story_bible_artifact",
        )
        draft = _required_current_artifact(state, "current_draft_artifact")
        continuity = _required_current_artifact(
            state,
            "current_continuity_artifact",
        )
        task = StoryBibleUpdateTask(
            production=production,
            unit=unit,
            source_story_bible=source_story_bible,
            accepted_draft=draft,
            continuity_report=continuity,
            accepted_units=_accepted_artifacts(state),
        )
        result = await executor.update_story_bible(task)
        _validate_story_bible_update(task, result)
        await observer.node_completed(
            production.workflow_run_id,
            ProductionNode.STORY_BIBLE_UPDATE,
            (result.update_artifact, result.story_bible_artifact),
        )
        update_state = _artifact_to_state(result.update_artifact)
        story_bible_state = _artifact_to_state(result.story_bible_artifact)
        return {
            "current_story_bible_artifact": story_bible_state,
            "current_story_bible_update_artifact": update_state,
            "story_bible_update_artifacts": [
                *state.get("story_bible_update_artifacts", []),
                update_state,
            ],
            "story_bible_artifacts": [
                *state.get("story_bible_artifacts", []),
                story_bible_state,
            ],
        }

    return update_story_bible


def _accept_node(
    observer: SceneProductionWorkflowObserver,
) -> ProductionNodeCallable:
    async def accept(state: ProductionGraphState) -> dict[str, Any]:
        production = _production_from_state(state)
        await observer.node_started(production.workflow_run_id, ProductionNode.ACCEPT)
        unit_index = _require_integer(state, "current_unit_index")
        unit = _current_unit(state, production)
        draft = _required_current_artifact(state, "current_draft_artifact")
        critique = _required_current_artifact(state, "current_critique_artifact")
        continuity = _required_current_artifact(
            state,
            "current_continuity_artifact",
        )
        story_bible_update = _required_current_artifact(
            state,
            "current_story_bible_update_artifact",
        )
        story_bible = _required_current_artifact(
            state,
            "current_story_bible_artifact",
        )
        revision_number = _require_integer(state, "current_revision_number")
        reason = _current_acceptance_reason(state)
        accepted: AcceptedProductionUnitState = {
            "unit_id": unit.unit_id,
            "unit_number": unit.unit_number,
            "artifact": _artifact_to_state(draft),
            "critique_artifact": _artifact_to_state(critique),
            "continuity_artifact": _artifact_to_state(continuity),
            "story_bible_update_artifact": _artifact_to_state(story_bible_update),
            "story_bible_artifact": _artifact_to_state(story_bible),
            "revision_cycles_used": revision_number,
            "dialogue_runs": _require_integer(state, "current_dialogue_runs"),
            "acceptance_reason": reason.value,
        }
        await observer.node_completed(
            production.workflow_run_id,
            ProductionNode.ACCEPT,
            (draft, critique, continuity, story_bible_update, story_bible),
        )
        next_index = unit_index + 1
        return {
            "accepted_units": [*state.get("accepted_units", []), accepted],
            "current_unit_index": next_index,
            "current_revision_number": 0,
            "current_draft_artifact": None,
            "current_critique_artifact": None,
            "current_continuity_artifact": None,
            "pending_continuity_artifact": None,
            "current_continuity_history": [],
            "current_story_bible_update_artifact": None,
            "current_dialogue_runs": 0,
            "current_acceptance_reason": None,
            "critique_requires_revision": False,
            "critique_blocking_issue_count": 0,
            "critique_adjudicable_issue_count": 0,
            "critique_blocking_issue_indexes": [],
            "revision_scheduled": False,
            "adjudication_required": False,
            "adjudication_completed": False,
            "production_complete": next_index == len(production.units),
        }

    return accept


def _route_after_draft(state: ProductionGraphState) -> str:
    production = _production_from_state(state)
    unit = _current_unit(state, production)
    return "dialogue" if unit.dialogue_pass is not None else "critique"


def _continuity_terminal_failure_message(
    report: ContinuityReport,
    revision_number: int,
    *,
    review_gates: str | None = None,
) -> str:
    """Return a bounded, cause-oriented terminal diagnostic without story prose."""
    blockers = [finding for finding in report.findings if finding.blocks_approval]
    details = [
        {
            "finding_id": finding.id,
            "category": finding.category.value,
            "basis": finding.basis.value if finding.basis is not None else None,
            "recheck_disposition": (
                finding.recheck_disposition.value
                if finding.recheck_disposition is not None
                else None
            ),
        }
        for finding in blockers[:8]
    ]
    return (
        "continuity_revision_limit_reached: blocking findings remain after "
        f"revision {revision_number}"
        + (f"; review_gates={review_gates}" if review_gates is not None else "")
        + f"; blockers={details}"
    )


def _route_after_continuity(state: ProductionGraphState) -> str:
    if state.get("adjudication_required") is True:
        return (
            "adjudicate_critic" if state.get("critique_blocking_issue_count", 0) else "adjudicate"
        )
    return "revise" if state.get("revision_scheduled") is True else "update"


def _route_after_acceptance(state: ProductionGraphState) -> str:
    if state.get("production_complete") is True:
        return "complete"
    unit = state["production_units"][state["current_unit_index"]]
    return "reuse" if unit.get("source_draft") else "next"


def _current_acceptance_reason(
    state: ProductionGraphState,
) -> UnitAcceptanceReason:
    """Read the deterministic disposition derived by the critic node."""
    reason = state.get("current_acceptance_reason")
    if not isinstance(reason, str):
        raise SceneProductionStateError("current acceptance reason is missing")
    try:
        return UnitAcceptanceReason(reason)
    except ValueError as error:
        raise SceneProductionStateError("current acceptance reason is invalid") from error


def _dialogue_scene_input(
    production: SceneProductionInput,
    unit: ProductionUnitInput,
    draft: ArtifactReference,
    accepted: tuple[ArtifactReference, ...],
    story_bible: ArtifactReference,
) -> DialogueSceneInput:
    configuration = unit.dialogue_pass
    if configuration is None:
        raise SceneProductionStateError("production unit has no dialogue configuration")
    return DialogueSceneInput(
        workflow_run_id=production.workflow_run_id,
        model_profile_id=production.model_profile_id,
        scene_id=unit.unit_id,
        scene_plan=unit.plan,
        characters=unit.dialogue_characters(),
        context_artifacts=_unique_references(
            (
                production.approved_blueprint,
                story_bible,
                *production.global_context_artifacts,
                *unit.context_artifacts,
                *accepted,
                draft,
            )
        ),
        ending_options=configuration.ending_options,
        call_budget=production.call_budget,
        minimum_rounds=configuration.minimum_rounds,
        maximum_rounds=configuration.maximum_rounds,
    )


def _production_from_state(state: ProductionGraphState) -> SceneProductionInput:
    try:
        return SceneProductionInput(
            workflow_run_id=UUID(_require_text(state, "workflow_run_id")),
            model_profile_id=UUID(_require_text(state, "model_profile_id")),
            approved_blueprint=_artifact_from_state(
                _require_artifact_state(state, "approved_blueprint")
            ),
            initial_story_bible=_artifact_from_state(
                _require_artifact_state(state, "initial_story_bible")
            ),
            units=tuple(_unit_from_state(unit) for unit in state.get("production_units", [])),
            global_context_artifacts=tuple(
                _artifact_from_state(reference)
                for reference in state.get("global_context_artifacts", [])
            ),
            call_budget=ModelCallBudget(
                max_input_tokens=_require_integer(
                    state,
                    "production_max_input_tokens",
                ),
                max_output_tokens=_require_integer(
                    state,
                    "production_max_output_tokens",
                ),
                max_cost_usd=Decimal(_require_text(state, "production_max_cost_usd")),
            ),
            prompt_template_version=_require_text(
                state,
                "production_prompt_template_version",
            ),
            maximum_revision_cycles=_require_integer(
                state,
                "maximum_revision_cycles",
            ),
        )
    except (ArithmeticError, KeyError, TypeError, ValueError) as error:
        raise SceneProductionStateError(
            "production checkpoint contains invalid run input"
        ) from error


def _current_unit(
    state: ProductionGraphState,
    production: SceneProductionInput,
) -> ProductionUnitInput:
    index = _require_integer(state, "current_unit_index")
    if index < 0 or index >= len(production.units):
        raise SceneProductionStateError("production checkpoint has no current unit")
    return production.units[index]


def _accepted_artifacts(
    state: ProductionGraphState,
) -> tuple[ArtifactReference, ...]:
    return tuple(_accepted_from_state(item).artifact for item in state.get("accepted_units", []))


def _validate_draft(
    unit: ProductionUnitInput,
    revision_number: int,
    result: SceneDraftResult,
    inputs: tuple[ArtifactReference, ...],
) -> None:
    _require_artifact_kind(result.artifact, ArtifactKind.SCENE_DRAFT)
    _require_new_version(result.artifact, inputs)
    draft = result.draft
    if (
        draft.scene_id != unit.unit_id
        or draft.scene_number != unit.unit_number
        or draft.revision_number != revision_number
    ):
        raise SceneProductionStateError("scene draft does not match its assigned production unit")
    if not draft.is_complete:
        raise SceneProductionStateError("incomplete scene draft cannot advance")


def _validate_critique(
    task: SceneCritiqueTask,
    result: SceneCritiqueResult,
) -> None:
    _require_artifact_kind(result.artifact, ArtifactKind.CRITIQUE)
    _require_new_version(
        result.artifact,
        (
            task.draft,
            *task.critique_history,
            *((task.disputed_critique,) if task.disputed_critique else ()),
        ),
    )
    critique = result.critique
    if (
        critique.target_artifact_kind is not ArtifactKind.SCENE_DRAFT
        or critique.target_artifact_key != task.draft.artifact_key
        or critique.target_artifact_version_id != task.draft.version_id
    ):
        raise SceneProductionStateError("scene critique does not target its assigned draft version")


def _validate_continuity(
    task: ContinuityCheckTask,
    result: ContinuityCheckResult,
) -> None:
    _require_artifact_kind(result.artifact, ArtifactKind.CONTINUITY_REPORT)
    _require_new_version(
        result.artifact,
        (
            task.story_bible,
            task.draft,
            task.unit.plan,
            *task.continuity_history,
            *((task.previous_continuity,) if task.previous_continuity is not None else ()),
        ),
    )
    report = result.report
    if (
        report.story_bible_version_id != task.story_bible.version_id
        or report.scene_version_id != task.draft.version_id
        or report.scene_plan_version_id != task.unit.plan.version_id
        or report.scene_id != task.unit.unit_id
        or report.scene_number != task.unit.unit_number
    ):
        raise SceneProductionStateError(
            "continuity report does not target its assigned bible, plan, and draft"
        )


def _validate_story_bible_update(
    task: StoryBibleUpdateTask,
    result: StoryBibleUpdateResult,
) -> None:
    _require_artifact_kind(
        result.update_artifact,
        ArtifactKind.STORY_BIBLE_UPDATE,
    )
    _require_artifact_kind(result.story_bible_artifact, ArtifactKind.STORY_BIBLE)
    inputs = (
        task.source_story_bible,
        task.accepted_draft,
        task.continuity_report,
    )
    _require_new_version(result.update_artifact, inputs)
    _require_new_version(
        result.story_bible_artifact,
        (*inputs, result.update_artifact),
    )
    update = result.update
    accepted_scene = update.accepted_scene
    if (
        result.source_story_bible.source_blueprint_version_id
        != task.production.approved_blueprint.version_id
        or update.source_story_bible_version_id != task.source_story_bible.version_id
        or update.continuity_report_version_id != task.continuity_report.version_id
        or accepted_scene.scene_id != task.unit.unit_id
        or accepted_scene.scene_number != task.unit.unit_number
        or accepted_scene.artifact_version_id != task.accepted_draft.version_id
    ):
        raise SceneProductionStateError(
            "story-bible update does not target its assigned source and accepted scene"
        )
    if tuple(
        scene.artifact_version_id for scene in result.source_story_bible.accepted_scenes
    ) != tuple(reference.version_id for reference in task.accepted_units):
        raise SceneProductionStateError(
            "source story bible does not match previously accepted scene versions"
        )
    expected_scene_identity = tuple(
        (unit.unit_id, unit.unit_number)
        for unit in task.production.units[: len(task.accepted_units)]
    )
    if (
        tuple(
            (scene.scene_id, scene.scene_number)
            for scene in result.source_story_bible.accepted_scenes
        )
        != expected_scene_identity
    ):
        raise SceneProductionStateError(
            "source story bible does not match previously accepted scene identities"
        )
    try:
        validate_story_bible_transition(
            result.source_story_bible,
            update,
            result.story_bible,
        )
    except StoryBibleInvariantError as error:
        raise SceneProductionStateError(str(error)) from error


def _current_critique_history(
    state: ProductionGraphState, revision_number: int
) -> tuple[ArtifactReference, ...]:
    if revision_number == 0:
        return ()
    history = state.get("critique_artifacts", [])
    if len(history) < revision_number:
        raise SceneProductionStateError("scene revision is missing its exact critique history")
    return tuple(_artifact_from_state(item) for item in history[-revision_number:])


def _all_inputs(task: SceneWritingTask) -> tuple[ArtifactReference, ...]:
    return (
        task.production.approved_blueprint,
        task.unit.plan,
        *(character.artifact for character in task.unit.characters),
        *task.production.global_context_artifacts,
        *task.unit.context_artifacts,
        *task.accepted_units,
        task.story_bible,
        *((task.previous_draft,) if task.previous_draft is not None else ()),
        *task.critique_history,
        *((task.previous_critique,) if task.previous_critique is not None else ()),
        *((task.previous_continuity,) if task.previous_continuity is not None else ()),
    )


def _unit_to_state(unit: ProductionUnitInput) -> ProductionUnitState:
    dialogue = unit.dialogue_pass
    state: ProductionUnitState = {
        "unit_id": unit.unit_id,
        "unit_number": unit.unit_number,
        "plan": _artifact_to_state(unit.plan),
        "characters": [
            {
                "character_id": character.character_id,
                "artifact": _artifact_to_state(character.artifact),
            }
            for character in unit.characters
        ],
        "context_artifacts": [
            _artifact_to_state(reference) for reference in unit.context_artifacts
        ],
        "dialogue_pass": (
            None
            if dialogue is None
            else {
                "character_ids": list(dialogue.character_ids),
                "ending_options": list(dialogue.ending_options),
                "minimum_rounds": dialogue.minimum_rounds,
                "maximum_rounds": dialogue.maximum_rounds,
            }
        ),
    }
    if unit.source_draft:
        state["source_draft"] = _artifact_to_state(unit.source_draft)
    if unit.accepted_history:
        state["accepted_history"] = [_artifact_to_state(r) for r in unit.accepted_history]
    return state


def _unit_from_state(value: ProductionUnitState) -> ProductionUnitInput:
    try:
        raw_dialogue = value["dialogue_pass"]
        dialogue = (
            None
            if raw_dialogue is None
            else DialoguePassConfiguration(
                character_ids=cast(
                    tuple[str, str],
                    tuple(raw_dialogue["character_ids"]),
                ),
                ending_options=tuple(raw_dialogue["ending_options"]),
                minimum_rounds=raw_dialogue["minimum_rounds"],
                maximum_rounds=raw_dialogue["maximum_rounds"],
            )
        )
        return ProductionUnitInput(
            source_draft=_optional_artifact_from_state(value.get("source_draft")),
            accepted_history=tuple(
                _artifact_from_state(r) for r in value.get("accepted_history", [])
            ),
            unit_id=value["unit_id"],
            unit_number=value["unit_number"],
            plan=_artifact_from_state(value["plan"]),
            characters=tuple(
                ProductionCharacterReference(
                    character_id=character["character_id"],
                    artifact=_artifact_from_state(character["artifact"]),
                )
                for character in value["characters"]
            ),
            context_artifacts=tuple(
                _artifact_from_state(reference) for reference in value["context_artifacts"]
            ),
            dialogue_pass=dialogue,
        )
    except (KeyError, TypeError, ValueError) as error:
        raise SceneProductionStateError("production checkpoint has an invalid unit") from error


def _accepted_from_state(
    value: AcceptedProductionUnitState,
) -> AcceptedProductionUnit:
    try:
        return AcceptedProductionUnit(
            unit_id=value["unit_id"],
            unit_number=value["unit_number"],
            artifact=_artifact_from_state(value["artifact"]),
            critique_artifact=_artifact_from_state(value["critique_artifact"]),
            continuity_artifact=_artifact_from_state(value["continuity_artifact"]),
            story_bible_update_artifact=_artifact_from_state(value["story_bible_update_artifact"]),
            story_bible_artifact=_artifact_from_state(value["story_bible_artifact"]),
            revision_cycles_used=value["revision_cycles_used"],
            dialogue_runs=value["dialogue_runs"],
            acceptance_reason=UnitAcceptanceReason(value["acceptance_reason"]),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise SceneProductionStateError(
            "production checkpoint has an invalid accepted unit"
        ) from error


def _artifact_to_state(
    reference: ArtifactReference,
) -> DialogueArtifactReferenceState:
    return {
        "kind": reference.kind.value,
        "artifact_key": reference.artifact_key,
        "version_id": str(reference.version_id),
        "schema_version": reference.schema_version,
    }


def _artifact_from_state(
    value: DialogueArtifactReferenceState,
) -> ArtifactReference:
    try:
        return ArtifactReference(
            kind=ArtifactKind(value["kind"]),
            artifact_key=value["artifact_key"],
            version_id=UUID(value["version_id"]),
            schema_version=value["schema_version"],
        )
    except (KeyError, TypeError, ValueError) as error:
        raise SceneProductionStateError(
            "production checkpoint has an invalid artifact reference"
        ) from error


def _optional_artifact_from_state(
    value: DialogueArtifactReferenceState | None,
) -> ArtifactReference | None:
    return None if value is None else _artifact_from_state(value)


def _required_current_artifact(
    state: ProductionGraphState,
    key: str,
) -> ArtifactReference:
    raw = state.get(key)
    if not isinstance(raw, dict):
        raise SceneProductionStateError(f"{key} is missing from production checkpoint")
    return _artifact_from_state(cast(DialogueArtifactReferenceState, raw))


def _require_artifact_state(
    state: Mapping[str, object],
    key: str,
) -> DialogueArtifactReferenceState:
    value = state.get(key)
    if not isinstance(value, dict):
        raise SceneProductionStateError(f"{key} is missing from production checkpoint")
    return cast(DialogueArtifactReferenceState, value)


def _require_text(state: Mapping[str, object], key: str) -> str:
    value = state.get(key)
    if not isinstance(value, str) or not value:
        raise SceneProductionStateError(f"{key} is missing from production checkpoint")
    return value


def _require_integer(state: Mapping[str, object], key: str) -> int:
    value = state.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise SceneProductionStateError(f"{key} is missing from production checkpoint")
    return value


def _require_artifact_kind(
    reference: ArtifactReference,
    expected: ArtifactKind,
) -> None:
    if reference.kind is not expected:
        raise SceneProductionStateError(
            f"expected {expected.value} output, received {reference.kind.value}"
        )


def _require_new_version(
    output: ArtifactReference,
    inputs: tuple[ArtifactReference, ...],
) -> None:
    if output.version_id in {reference.version_id for reference in inputs}:
        raise SceneProductionStateError(
            "production node reused an input artifact version as output"
        )


def _unique_references(
    references: tuple[ArtifactReference, ...],
) -> tuple[ArtifactReference, ...]:
    unique: dict[UUID, ArtifactReference] = {}
    for reference in references:
        unique.setdefault(reference.version_id, reference)
    return tuple(unique.values())


def _node_policy(node: ProductionNode) -> dict[str, Any]:
    definition = PRODUCTION_NODE_DEFINITIONS[node]
    return {
        "retry_policy": RetryPolicy(
            max_attempts=definition.max_attempts,
            jitter=False,
            retry_on=RetryableSceneProductionError,
        ),
        "timeout": definition.timeout_seconds,
    }


def _runnable(
    action: ProductionNodeCallable,
) -> Runnable[ProductionGraphState, Any]:
    return RunnableLambda(action)
