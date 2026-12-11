"""Opt-in first-offer experiment. Use one disposable workflow process per planning path."""

from collections.abc import Iterator
from contextlib import contextmanager
from copy import copy
from typing import Any, Literal
from unittest.mock import patch

from open_hollywood_api.persistence.models import ArtifactVersion
from open_hollywood_api.services import blueprint_model_executor as planning
from open_hollywood_engine.artifacts import (
    ArtifactKind,
    Character,
    Premise,
    Relationship,
    StoryBlueprint,
)
from open_hollywood_engine.artifacts.schemas import NonEmptyText
from open_hollywood_engine.workflows import BlueprintNode, BlueprintNodeTask
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Connection, event
from sqlalchemy.orm import Mapper

REFINED_VERSION = "encounter-pilot-v2"


class Encounter(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, str_min_length=1)
    contract: Literal["encounter-v1"]
    history: str
    action: str
    response: str
    open_choice: str


class IntegratedPlan(planning._IntegrationOutput):
    resolution: Premise = Field(description="Resolve the encounter using the cast and world.")


class CharacterAtChoice(Character):
    arc: NonEmptyText = Field(
        validation_alias="choice_under_pressure",
        description="What the person wants at the point of choice, what could sway them, "
        "and what they stand to lose by acting or holding back.",
    )


class RelationshipAtChoice(Relationship):
    arc: NonEmptyText = Field(
        validation_alias="choice_under_pressure",
        description="What one person can ask, offer or withhold, and what it would cost "
        "the other to accept or resist.",
    )


class CastAtChoice(planning._CharacterOutput):
    characters: tuple[CharacterAtChoice, ...] = Field(min_length=2, max_length=5)
    relationships: tuple[RelationshipAtChoice, ...] = Field(min_length=1)


CHARACTER_INSTRUCTION = (
    "Develop the cast and relationships up to the decisive choice. Ground each person's "
    "desire and hesitation in their history together, the genre and the setting. "
    "Show what could sway them and what each response could cost. Keep every dossier field "
    "at the point of decision. In stakes and relationship histories, describe an uncertain "
    "consequence as a possibility. Integration chooses any outcome the producer left open. "
    "Preserve an outcome the producer specified and explore the choices still open on the way."
)


def encounter_overrides(*, refined: bool) -> dict[str, Any]:
    """Build fresh per-run assembly state. The first rehearsal keeps its original contract."""
    node = BlueprintNode
    models = {**planning._OUTPUT_MODELS, node.PREMISE: Encounter, node.INTEGRATION: IntegratedPlan}
    instructions = {
        **planning._NODE_INSTRUCTIONS,
        node.BRIEF: "Keep producer facts, genre and setting. Leave invented endings open.",
        node.PREMISE: "Develop one action and reply. If generic, try another within this call. "
        "Return the history and unresolved choice.",
        node.CHARACTER_SPECIALIST: "Develop motives, stakes and relationships under pressure. "
        "Let character arcs describe the choice each faces.",
        node.WORLD_SPECIALIST: "Develop places and rules that change the cost of a choice. "
        "Use stable identifiers and leave character references empty.",
        node.INTEGRATION: "Use the encounter, cast and world to decide the turn and ending. "
        "Honor any ending specified by the producer. Return the resolution, beats and scenes.",
    }
    if refined:
        models[node.CHARACTER_SPECIALIST] = CastAtChoice
        instructions[node.CHARACTER_SPECIALIST] = CHARACTER_INSTRUCTION
    render_invariants = planning._output_invariants
    materialize = planning._materialize_output
    validate = planning._validate_output
    artifact_outputs = planning._artifact_outputs
    resolutions: dict[str, planning._Execution] = {}

    def invariants(**kwargs: Any) -> dict[str, object]:
        result = render_invariants(**kwargs)
        if kwargs["node"] is node.INTEGRATION:
            result["generate_only"] = list(IntegratedPlan.model_fields)
        return result

    def assemble(
        node: BlueprintNode, output: BaseModel, execution: planning._Execution
    ) -> BaseModel:
        if isinstance(output, Encounter):
            return output
        if isinstance(output, IntegratedPlan):
            # Project the resolution only for assembly. Keep the original encounter lineage.
            view = copy(execution)
            view.inputs = tuple(
                {**item, "content": output.resolution.model_dump(mode="json")}
                if item["artifact_kind"] == ArtifactKind.PREMISE
                else item
                for item in execution.inputs
            )
            blueprint = materialize(node, output, view)
            resolutions[execution.task_fingerprint] = view
            return blueprint
        return materialize(node, output, execution)

    def check(
        task: BlueprintNodeTask, output: planning._BlueprintOutput, execution: planning._Execution
    ) -> None:
        if isinstance(output, StoryBlueprint):
            execution = resolutions.pop(execution.task_fingerprint)
        validate(task, output, execution)

    def artifacts(
        node: BlueprintNode, output: planning._BlueprintOutput | Encounter
    ) -> tuple[tuple[ArtifactKind, BaseModel], ...]:
        if isinstance(output, Encounter):
            return ((ArtifactKind.PREMISE, output),)
        return artifact_outputs(node, output)

    return {
        "BLUEPRINT_MODEL_PROMPT_VERSION": REFINED_VERSION if refined else "offline-encounter-v1",
        "_OUTPUT_MODELS": models,
        "_NODE_INSTRUCTIONS": instructions,
        "_output_invariants": invariants,
        "_materialize_output": assemble,
        "_validate_output": check,
        "_artifact_outputs": artifacts,
    }


@contextmanager
def refined_encounter_planner() -> Iterator[None]:
    """Install the frozen alternate planner around a fresh project's first-offer workflow."""

    def tag_encounter(
        mapper: Mapper[ArtifactVersion], connection: Connection, target: ArtifactVersion
    ) -> None:
        if target.content.get("contract") == "encounter-v1":
            Encounter.model_validate(target.content)
            target.schema_version = "encounter-v1"

    response_schema = planning._response_schema

    def schema(**kwargs: Any) -> dict[str, Any]:
        result = response_schema(**kwargs)
        if kwargs["output_model"] is IntegratedPlan:
            # The strict transport rejects a description beside a reference (pilot v1).
            field = result["properties"]["resolution"]
            definition = result["$defs"]["Premise"]
            definition["description"] += " " + field.pop("description")
        return result

    with patch.multiple(planning, **encounter_overrides(refined=True), _response_schema=schema):
        event.listen(ArtifactVersion, "before_insert", tag_encounter)
        try:
            yield
        finally:
            event.remove(ArtifactVersion, "before_insert", tag_encounter)
