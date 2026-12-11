"""Experiment-only contracts and authored responses for the offline Innocence rehearsal."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from open_hollywood_api.services import blueprint_model_executor as planning
from open_hollywood_engine.artifacts import Beat, Premise, ScenePlan
from open_hollywood_engine.models import (
    ModelCostBasis,
    ModelRequest,
    ModelResponse,
    ModelTiming,
    ModelUsage,
)

from scripts.alternate_blueprint_pilot import Encounter, IntegratedPlan, encounter_overrides
from tests.evaluations.test_agentic_production import ProductionFixtureGateway

FIXTURE = Path(__file__).parent / "fixtures" / "innocence_encounter.json"
PRIVATE_VERSE = "In this house the company lets a singer finish the entire verse alone."
WAIT_FOR_NOTE = "When Laramy's breath fails, Mason habitually waits for him to find his own note."
PRESSURE_TO_WAIT = (
    "Mason wants Laramy to sing to him willingly. Giving the note could turn Ada's verse "
    "into an order. Waiting risks hearing the room answer in Laramy's place."
)
FIXED_END = "End with Mason striking Laramy once and Laramy still alive."
PUBLIC_TURN = "Mason gives him the note. The whole room sings Mason Dupree as the killer."
PRIVATE_TURN = "Mason gives him the note. In the waiting quiet Laramy sings Ada's original line."
WITHHELD_TURN = "Mason leaves the note hanging. The rail hands fill the gap without either man."
PUBLIC_END = "Laramy offers to sing Mason's part for him. Mason strikes him once, mid-offer."
PRIVATE_END = "Mason thanks him for the line he thought he had forgotten, then strikes him once."
WITHHELD_END = "Laramy cannot bear being left to sing alone. He hits Mason first."
FIXED_WITHHELD_END = (
    "Laramy asks quietly for his note. Mason strikes him once before he asks again."
)


def install_offline_contract(patch: pytest.MonkeyPatch) -> None:
    """Replay the original rehearsal and pilot-v1 character contract."""
    for name, value in encounter_overrides(refined=False).items():
        patch.setattr(planning, name, value)


def plan_from_inputs(turn: str, ending: str, opening: str) -> IntegratedPlan:
    titles = ("A drink beside a stranger", "The missing breath", "The last line")
    turns = (
        "The stranger sings above Mason and knows him by ear.",
        turn,
        ending,
    )
    causes = (
        opening,
        "Mason picked the supper crowd. 'You were singing beside me when Ada died,' "
        "he tells Laramy. 'You put my name in anyway.' Laramy draws breath for the old verse.",
        turn,
    )
    beats = tuple(
        Beat(
            id=f"beat_{i}",
            sequence=i,
            title=title,
            summary=action,
            purpose=title,
            cause=cause,
            effect=action,
            character_ids=("mason", "laramy"),
            location_id="rail_saloon",
            depends_on_beat_ids=(f"beat_{i - 1}",) if i > 1 else (),
        )
        for i, (title, cause, action) in enumerate(zip(titles, causes, turns, strict=True), 1)
    )
    scenes = tuple(
        ScenePlan(
            id=f"scene_{b.sequence}",
            scene_number=b.sequence,
            title=b.title,
            summary=b.summary,
            purpose=b.purpose,
            point_of_view_character_id="mason",
            character_ids=b.character_ids,
            location_id="rail_saloon",
            time_context="Supper hour, before the evening train.",
            entry_state=b.cause,
            goal="Hear the words Ada wrote.",
            conflict="Laramy still owns the tune.",
            turning_point=b.effect,
            outcome=b.effect,
            exit_state=b.effect,
            beat_ids=(b.id,),
            estimated_word_count=1000,
            required_elements=(b.cause,),
        )
        for b in beats
    )
    return IntegratedPlan(
        resolution=Premise(
            logline="A framed prisoner buys a drink beside the sheriff who once sang with him.",
            thematic_thesis="The body remembers how to help a man long after trust is gone.",
            central_conflict="Mason needs Laramy's voice to hear Ada's song one more time.",
            story_arc=" ".join((opening, *turns)),
            proposed_ending=ending,
            voice_and_style_guide="Begin in easy talk. Let the men's old timing betray them.",
        ),
        world_summary="Rail crews carry the town's murder ballad from one stop to the next.",
        beats=beats,
        scene_plans=scenes,
    )


class InnocenceGateway(ProductionFixtureGateway):
    """Only authored fixtures. The integrator selects its response from the delivered packet."""

    def __init__(
        self, *, private: bool, waits: bool, retry: bool, pressure_to_wait: bool = False
    ) -> None:
        self.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        if private:
            self.fixture["world"]["world_rules"][0]["statement"] = PRIVATE_VERSE
        if waits:
            self.fixture["cast"]["characters"][0]["initial_knowledge"] = [WAIT_FOR_NOTE]
        if pressure_to_wait:
            self.fixture["choice_under_pressure"]["old_duet"] = PRESSURE_TO_WAIT
        self.requests: list[ModelRequest] = []
        self.retry = retry

    async def generate(self, request: ModelRequest) -> ModelResponse:
        role = request.invocation.specialist_role
        payload = json.loads(request.messages[-1].content)
        if role == "blueprint_critic":
            response = await super().generate(request)
            critique = json.loads(response.content)
            critique.update(verdict="revise", summary="Clarify why Mason chose supper hour.")
            return replace(response, content=json.dumps(critique))
        if "unit_number" in payload["assignment"]:
            return await super().generate(request)
        inputs = payload["input_artifacts"]
        original = payload["frozen_user_premise"]
        opening = (
            "Mason, scarred and bearded, orders a drink beside a tipsy stranger. "
            "They talk about the price of a song."
        )
        if role == "brief_architect":
            value = dict(self.fixture["brief"])
            if original.endswith(FIXED_END):
                value["style_constraints"] = [*value["style_constraints"], FIXED_END]
        elif role == "premise_architect":
            if payload["output_schema"]["title"] == "Encounter":
                value = self.fixture["encounter"]
            else:
                value = plan_from_inputs(PUBLIC_TURN, PUBLIC_END, opening).resolution.model_dump()
        elif role == "world_builder":
            value = self.fixture["world"]
        elif role == "character_architect":
            value = self.fixture["cast"]
            if payload["output_schema"]["title"] == "CastAtChoice":
                pressures = self.fixture["choice_under_pressure"]
                value = {
                    group: [
                        {
                            **{key: v for key, v in row.items() if key != "arc"},
                            "choice_under_pressure": pressures[row["id"]],
                        }
                        for row in rows
                    ]
                    for group, rows in value.items()
                }
        elif role == "blueprint_integrator":
            player = next(i["content"] for i in inputs if i["artifact_key"] == "character_mason")
            duet = next(i["content"] for i in inputs if i["artifact_kind"] == "relationship")
            rule = next(i["content"] for i in inputs if i["artifact_kind"] == "world_rule")
            brief = next(i["content"] for i in inputs if i["artifact_kind"] == "creative_brief")
            if WAIT_FOR_NOTE in player["initial_knowledge"] or duet["arc"] == PRESSURE_TO_WAIT:
                turn, ending = WITHHELD_TURN, WITHHELD_END
            elif rule["statement"] == PRIVATE_VERSE:
                turn, ending = PRIVATE_TURN, PRIVATE_END
            else:
                turn, ending = PUBLIC_TURN, PUBLIC_END
            if FIXED_END in brief["style_constraints"]:
                if turn == WITHHELD_TURN:
                    ending = FIXED_WITHHELD_END
                ending += " Laramy lives."
            encounter = next(i["content"] for i in inputs if i["artifact_kind"] == "premise")
            if "contract" in encounter:
                opening += " " + Encounter.model_validate(encounter).action
            plan = plan_from_inputs(turn, ending, opening)
            value = plan.model_dump(mode="json")
            if payload["output_schema"]["title"] != "IntegratedPlan":
                del value["resolution"]
            if self.retry:
                self.retry = False
                value["scene_plans"][1]["beat_ids"] = ["missing_beat"]
        else:
            raise AssertionError(f"Unexpected rehearsal role {role}")
        self.requests.append(request)
        assert request.provider and request.deployment
        return ModelResponse(
            model_identifier=request.model_identifier,
            provider=request.provider,
            deployment=request.deployment,
            content=json.dumps(value),
            thinking=None,
            finish_reason="stop",
            created_at=datetime.now(UTC),
            usage=ModelUsage(input_tokens=300, output_tokens=500),
            timing=ModelTiming(total_ms=0),
            estimated_cost_usd=Decimal(0),
            cost_basis=ModelCostBasis.LOCAL_INFERENCE,
        )
