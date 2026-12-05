"""Apply a one-character revision to exact reviewed planning artifacts."""

from typing import Any

from open_hollywood_engine.artifacts import ArtifactKind, Character, Relationship, StoryBlueprint
from open_hollywood_engine.workflows import BlueprintCastChange
from pydantic import BaseModel, ConfigDict, Field


class CastRelationships(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    new_relationships: tuple[Relationship, ...] = Field(max_length=10)


class CastAddition(CastRelationships):
    character: Character


def validate_cast_change(change: BlueprintCastChange, blueprint: StoryBlueprint) -> None:
    if change.operation == "add":
        if len(blueprint.characters) >= 5:
            raise ValueError("Short fiction supports up to five significant characters.")
        if any(c.name.casefold() == change.character.casefold() for c in blueprint.characters):
            raise ValueError("A character with that name is already in the reviewed cast.")
    else:
        if len(blueprint.characters) <= 2:
            raise ValueError("Keep at least two significant characters in the story.")
        if not any(c.id == change.character for c in blueprint.characters):
            raise ValueError("Select a character from the current blueprint.")


def retired_cast_keys(change: BlueprintCastChange, blueprint: StoryBlueprint) -> tuple[str, ...]:
    if change.operation == "add":
        return ()
    return (
        f"character_{change.character}",
        *(
            f"relationship_{r.id}"
            for r in blueprint.relationships
            if change.character in (r.source_character_id, r.target_character_id)
        ),
    )


def cast_outputs(
    change: BlueprintCastChange,
    blueprint: StoryBlueprint,
    answer: CastRelationships,
) -> tuple[tuple[ArtifactKind, BaseModel], ...]:
    validate_cast_change(change, blueprint)
    ids = {c.id for c in blueprint.characters}
    updates: list[tuple[ArtifactKind, BaseModel]] = []
    if change.operation == "add":
        if (
            not isinstance(answer, CastAddition)
            or answer.character.name != change.character
            or answer.character.id in ids
        ):
            raise ValueError("Give the new character the requested name and a fresh ID.")
        ids.add(answer.character.id)
        updates.append((ArtifactKind.CHARACTER, answer.character))
    else:
        ids.remove(change.character)
        for loc in blueprint.locations:
            if change.character in loc.associated_character_ids:
                updates.append(
                    (
                        ArtifactKind.LOCATION,
                        loc.model_copy(
                            update={
                                "associated_character_ids": tuple(
                                    i for i in loc.associated_character_ids if i != change.character
                                )
                            }
                        ),
                    )
                )
        for rule in blueprint.world_rules:
            if change.character in rule.relevant_character_ids:
                updates.append(
                    (
                        ArtifactKind.WORLD_RULE,
                        rule.model_copy(
                            update={
                                "relevant_character_ids": tuple(
                                    i for i in rule.relevant_character_ids if i != change.character
                                )
                            }
                        ),
                    )
                )
    relationship_ids = {r.id for r in blueprint.relationships}
    surviving = [
        r for r in blueprint.relationships if {r.source_character_id, r.target_character_id} <= ids
    ]
    if not surviving and not answer.new_relationships:
        raise ValueError("Create at least one relationship between the remaining characters.")
    for relationship in answer.new_relationships:
        ends = {relationship.source_character_id, relationship.target_character_id}
        if relationship.id in relationship_ids or not ends <= ids:
            raise ValueError(
                "New relationships need unique IDs and two members of the revised cast."
            )
        if isinstance(answer, CastAddition) and answer.character.id not in ends:
            raise ValueError("New relationships for an addition must involve the added character.")
        relationship_ids.add(relationship.id)
        updates.append((ArtifactKind.RELATIONSHIP, relationship))
    brief = blueprint.creative_brief.model_copy(
        update={"target_significant_character_count": len(ids)}
    )
    return ((ArtifactKind.CREATIVE_BRIEF, brief), *updates)


def remove_plan_references(plan: dict[str, Any], character_id: str) -> dict[str, Any]:
    """Apply after the producer-directed edits so a solo scene can be reassigned."""
    updated = dict(plan)
    for section in ("beats", "scene_plans"):
        items = []
        for item in plan[section]:
            participants = [value for value in item["character_ids"] if value != character_id]
            revised = {**item, "character_ids": participants}
            if item.get("point_of_view_character_id") == character_id:
                revised["point_of_view_character_id"] = None
            items.append(revised)
        updated[section] = items
    return updated
