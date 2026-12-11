"""Exercise the control and encounter experiment on isolated, migrated SQLite projects."""

import hashlib
import json
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from open_hollywood_api.persistence.database import create_session_factory
from open_hollywood_api.persistence.models import ArtifactVersion, WorkflowRun
from open_hollywood_api.services.blueprint_model_executor import ProfileRoutedBlueprintNodeExecutor
from open_hollywood_api.services.blueprint_workflow import BlueprintWorkflowService
from open_hollywood_api.services.model_profiles import BUILTIN_PROFILE_IDS, ModelProfileStore
from open_hollywood_api.services.production_model_executor import ProfileRoutedProductionExecutor
from open_hollywood_api.services.production_workflow import SceneProductionService
from open_hollywood_api.services.workspace import WorkspaceStore
from open_hollywood_engine.artifacts import ArtifactKind, Premise, StoryBlueprint
from open_hollywood_engine.models import ModelDeployment, ModelProfileMode, ModelSelection
from open_hollywood_engine.models.openai_schema import strict_response_schema
from open_hollywood_engine.workflows import (
    INTERACTIVE_BLUEPRINT_BUDGET,
    BlueprintDecisionAction,
    BlueprintHumanDecision,
)
from open_hollywood_worker.runtime import INTERACTIVE_CONSTRAINTS, WorkflowWorker
from pydantic import ValidationError
from sqlalchemy import Engine

from scripts.alternate_blueprint_pilot import (
    CHARACTER_INSTRUCTION,
    REFINED_VERSION,
    CastAtChoice,
    Encounter,
    refined_encounter_planner,
)
from tests.innocence_rehearsal import (
    FIXED_END,
    FIXED_WITHHELD_END,
    FIXTURE,
    PRESSURE_TO_WAIT,
    PRIVATE_END,
    PRIVATE_TURN,
    PRIVATE_VERSE,
    PUBLIC_END,
    PUBLIC_TURN,
    WAIT_FOR_NOTE,
    WITHHELD_END,
    WITHHELD_TURN,
    InnocenceGateway,
    install_offline_contract,
)


def test_encounter_cannot_declare_a_resolution() -> None:
    encounter = json.loads(FIXTURE.read_text(encoding="utf-8"))["encounter"]
    for field in ("proposed_ending", "story_arc"):
        with pytest.raises(ValidationError, match="extra_forbidden"):
            Encounter.model_validate({**encounter, field: "A prescribed outcome."})


def test_refined_cast_rejects_the_previous_completed_arc_fields() -> None:
    cast = json.loads(FIXTURE.read_text(encoding="utf-8"))["cast"]
    with pytest.raises(ValidationError) as rejected:
        CastAtChoice.model_validate(cast)
    errors = {(error["loc"], error["type"]) for error in rejected.value.errors()}
    for section, rows in cast.items():
        for index in range(len(rows)):
            assert ((section, index, "arc"), "extra_forbidden") in errors
            assert ((section, index, "choice_under_pressure"), "missing") in errors


@pytest.fixture
def planning_version(case: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    if case.startswith("refined_"):
        with refined_encounter_planner():
            yield REFINED_VERSION
    elif case == "control":
        yield "12"
    else:
        install_offline_contract(monkeypatch)
        yield "offline-encounter-v1"


@pytest.mark.anyio
@pytest.mark.parametrize("anyio_backend", ["asyncio"])
@pytest.mark.parametrize(
    "case,turn,ending",
    [
        ("control", PUBLIC_TURN, PUBLIC_END),
        ("encounter", PUBLIC_TURN, PUBLIC_END),
        ("character", WITHHELD_TURN, WITHHELD_END),
        ("setting", PRIVATE_TURN, PRIVATE_END),
        ("fixed_public", PUBLIC_TURN, PUBLIC_END),
        ("fixed_private", PRIVATE_TURN, PRIVATE_END),
        ("fixed_character", WITHHELD_TURN, FIXED_WITHHELD_END),
        ("refined_encounter", PUBLIC_TURN, PUBLIC_END),
        ("refined_setting", PRIVATE_TURN, PRIVATE_END),
        ("refined_character", WITHHELD_TURN, WITHHELD_END),
        ("refined_pressure", WITHHELD_TURN, WITHHELD_END),
        ("refined_fixed_character", WITHHELD_TURN, FIXED_WITHHELD_END),
        ("refined_fixed_pressure", WITHHELD_TURN, FIXED_WITHHELD_END),
    ],
)
async def test_from_premise_to_first_offer(
    case: str,
    turn: str,
    ending: str,
    migrated_database_path: Path,
    database_engine: Engine,
    planning_version: str,
) -> None:
    book = Path(__file__).resolve().parents[2] / "open_hollywood_bible/alternate_blueprint_plan.md"
    original = book.read_text(encoding="utf-8").split("```text\n", 1)[1].split("\n```", 1)[0]
    assert hashlib.sha256(original.encode()).hexdigest() == (
        "3ddc15878ef54b95a07ec58b83693db321b6b4585628b92fcd42311637e9e499"
    )
    scenario = case.removeprefix("refined_")
    refined = planning_version == REFINED_VERSION
    private = scenario in {"setting", "fixed_private"}
    waits = scenario in {"character", "fixed_character"}
    pressure_to_wait = scenario in {"pressure", "fixed_pressure"}
    fixed = scenario.startswith("fixed_")
    prompt = original + ("\n\n" + FIXED_END if fixed else "")
    gateway = InnocenceGateway(
        private=private,
        waits=waits,
        retry=scenario == "encounter",
        pressure_to_wait=pressure_to_wait,
    )
    sessions = create_session_factory(database_engine)
    profiles = ModelProfileStore(sessions)
    profiles.list_profiles()
    profile_id = BUILTIN_PROFILE_IDS[ModelProfileMode.LOCAL]
    profiles.configure_profile(
        profile_id,
        local_model=ModelSelection(
            provider="ollama",
            model_identifier="fixture-local",
            deployment=ModelDeployment.LOCAL,
        ),
        cloud_model=None,
    )
    profiles.activate_profile(profile_id)
    project = WorkspaceStore(sessions).create_story_project(
        request_id=uuid4(),
        title="Innocence",
        premise=prompt,
    )
    executor = ProfileRoutedBlueprintNodeExecutor(session_factory=sessions, gateway=gateway)
    production = SceneProductionService(
        database_path=migrated_database_path,
        session_factory=sessions,
        executor=ProfileRoutedProductionExecutor(session_factory=sessions, gateway=gateway),
    )
    async with BlueprintWorkflowService(migrated_database_path, sessions, executor) as planning:
        worker = WorkflowWorker(
            session_factory=sessions,
            blueprint_service=planning,
            production_service=production,
            poll_interval_seconds=0.01,
        )
        candidate = worker._next_candidate()
        assert candidate and candidate.workflow_run_id == project.workflow_run_id
        with sessions.begin() as session:
            run = session.get_one(WorkflowRun, project.workflow_run_id)
            assert run.budget == INTERACTIVE_BLUEPRINT_BUDGET.to_data()
            run.input_state = {**run.input_state, "run_seed": 1938995755}
        offer = await planning.execute(project.workflow_run_id)
        assert offer.interrupt_id

    # Examine the actual serialized specialist inputs and their immutable version lineage.
    counts = Counter(r.invocation.specialist_role for r in gateway.requests)
    assert counts == {
        "brief_architect": 1,
        "premise_architect": 1,
        "world_builder": 1,
        "character_architect": 1,
        "blueprint_integrator": 2 if scenario == "encounter" else 1,
        "blueprint_critic": 1,
    }
    with sessions() as session:
        for request in gateway.requests:
            payload = json.loads(request.messages[-1].content)
            role = request.invocation.specialist_role
            assert request.settings.seed == 1938995755
            assert payload["frozen_user_premise"] == prompt
            assert payload["frozen_benchmark_constraints"] == INTERACTIVE_CONSTRAINTS
            assert payload["assignment"]["human_revision_instruction"] is None
            assert request.invocation.prompt_template_version == planning_version
            items = payload["input_artifacts"]
            assert {UUID(i["artifact_version_id"]) for i in items} == set(
                request.invocation.input_artifact_version_ids
            )
            for item in items:
                stored = session.get_one(ArtifactVersion, UUID(item["artifact_version_id"]))
                assert stored.artifact.project_id == project.project_id
                assert stored.content == item["content"]
                if refined and item["artifact_kind"] == "premise":
                    assert stored.schema_version == "encounter-v1"
            if role == "brief_architect":
                assert items == []
            if role != "blueprint_critic":
                for phrase in ("county attorney", "bartender", "dirty jobs", "Laramy's deputy"):
                    assert phrase not in request.messages[-1].content
            if role == "character_architect":
                assert (CHARACTER_INSTRUCTION in request.messages[0].content) == refined
                schema = payload["output_schema"]
                assert request.response_schema == schema
                for group in ("characters", "relationships"):
                    ref = schema["properties"][group]["items"]["$ref"].split("/")[-1]
                    row = schema["$defs"][ref]
                    assert ("arc" in row["properties"]) != refined
                    assert ("choice_under_pressure" in row["required"]) == refined
                if refined:
                    assert "Mason" not in request.messages[0].content
                    assert strict_response_schema(schema)["additionalProperties"] is False
            if role == "blueprint_integrator":
                by_key = {i["artifact_key"]: i["content"] for i in items}
                premise = next(i["content"] for i in items if i["artifact_kind"] == "premise")
                if case == "control":
                    assert Premise.model_validate(premise).proposed_ending == PUBLIC_END
                else:
                    Encounter.model_validate(premise)
                    assert "resolution" in payload["output_invariants"]["generate_only"]
                    assert not any(
                        e in json.dumps(items) for e in (PUBLIC_END, PRIVATE_END, WITHHELD_END)
                    )
                assert (by_key["world_rule_last_line"]["statement"] == PRIVATE_VERSE) == private
                assert (WAIT_FOR_NOTE in by_key["character_mason"]["initial_knowledge"]) == waits
                if refined:
                    assert (by_key["relationship_old_duet"]["arc"] == PRESSURE_TO_WAIT) == (
                        pressure_to_wait
                    )
                    for item in items:
                        if item["artifact_kind"] in {"character", "relationship"}:
                            row = item["content"]
                            assert row["arc"] == gateway.fixture["choice_under_pressure"][row["id"]]
                            assert "choice_under_pressure" not in row
                    wire = strict_response_schema(payload["output_schema"])
                    assert wire["properties"]["resolution"] == {"$ref": "#/$defs/Premise"}
        reference = next(r for r in offer.artifacts if r.kind is ArtifactKind.STORY_BLUEPRINT)
        critique = next(r for r in offer.artifacts if r.kind is ArtifactKind.CRITIQUE)
        review = session.get_one(ArtifactVersion, critique.version_id).content
        assert review["target_artifact_version_id"] == str(reference.version_id)
        assert review["verdict"] == "revise"
        blueprint = StoryBlueprint.model_validate(
            session.get_one(ArtifactVersion, reference.version_id).content
        )
        assert blueprint.creative_brief.original_premise == prompt
        assert blueprint.scene_plans[1].turning_point == turn
        assert (
            blueprint.proposed_ending
            == blueprint.scene_plans[-1].outcome
            == ending + (" Laramy lives." if fixed else "")
        )
    if scenario != "encounter":
        return
    # Reopen the durable checkpoint, approve the exact first offer and replay the decision.
    decision = BlueprintHumanDecision(
        id=uuid4(), interrupt_id=offer.interrupt_id, action=BlueprintDecisionAction.APPROVE
    )
    async with BlueprintWorkflowService(migrated_database_path, sessions, executor) as reopened:
        assert (await reopened.inspect(project.workflow_run_id)).interrupt_id == offer.interrupt_id
        accepted = await reopened.resume(project.workflow_run_id, decision)
        assert await reopened.resume(project.workflow_run_id, decision) == accepted
        assert len(gateway.requests) == 7
    async with production:
        handoff = await production.prepare(project.workflow_run_id, reference)
        assert handoff.approved_blueprint.version_id == reference.version_id
        await production.execute(project.workflow_run_id, reference)
    writers = [r for r in gateway.requests if r.invocation.specialist_role == "scene_writer"]
    assert len(writers) == 3
    for writer in writers:
        assert reference.version_id in writer.invocation.input_artifact_version_ids
    assert PUBLIC_TURN in writers[1].messages[-1].content
    assert PUBLIC_END in writers[-1].messages[-1].content
