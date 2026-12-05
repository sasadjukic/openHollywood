"""Producer cast revisions enforce short-fiction bounds and repair references."""

import pytest
from open_hollywood_api.services.cast_revisions import (
    CastRelationships,
    cast_outputs,
    remove_plan_references,
    retired_cast_keys,
    validate_cast_change,
)
from open_hollywood_engine.artifacts import ArtifactKind, StoryBlueprint
from open_hollywood_engine.workflows import BlueprintCastChange

from tests.artifacts.test_schemas import _blueprint


def expanded_cast(count: int) -> StoryBlueprint:
    blueprint = _blueprint().model_dump(mode="json")
    for name in ("Gary", "Ren", "Ivo")[: count - 2]:
        blueprint["characters"].append(
            {**blueprint["characters"][0], "name": name, "id": name.lower()}
        )
    blueprint["creative_brief"]["target_significant_character_count"] = count
    return StoryBlueprint.model_validate(blueprint)


def test_cast_change_bounds_and_stale_selection() -> None:
    with pytest.raises(ValueError, match="at least two"):
        validate_cast_change(
            BlueprintCastChange(operation="remove", character="mara"), _blueprint()
        )
    with pytest.raises(ValueError, match="up to five"):
        validate_cast_change(
            BlueprintCastChange(operation="add", character="Lia"), expanded_cast(5)
        )
    with pytest.raises(ValueError, match="current blueprint"):
        validate_cast_change(
            BlueprintCastChange(operation="remove", character="absent"), expanded_cast(3)
        )


def test_remove_replaces_last_relationship_and_repairs_world_and_pov_links() -> None:
    blueprint = expanded_cast(3)
    change = BlueprintCastChange(operation="remove", character="mara")
    assert set(retired_cast_keys(change, blueprint)) == {
        "character_mara",
        "relationship_mara_nikola",
    }
    with pytest.raises(ValueError, match="at least one relationship"):
        cast_outputs(change, blueprint, CastRelationships(new_relationships=()))
    relationship = blueprint.relationships[0].model_copy(
        update={"id": "gary_nikola", "source_character_id": "gary"}
    )
    updates = dict(
        cast_outputs(change, blueprint, CastRelationships(new_relationships=(relationship,)))
    )
    assert updates[ArtifactKind.WORLD_RULE].model_dump()["relevant_character_ids"] == ("nikola",)
    assert "mara" not in updates[ArtifactKind.LOCATION].model_dump()["associated_character_ids"]
    assert updates[ArtifactKind.RELATIONSHIP] == relationship
    assert (
        updates[ArtifactKind.CREATIVE_BRIEF].model_dump()["target_significant_character_count"] == 2
    )
    plan = remove_plan_references(blueprint.model_dump(mode="json"), "mara")
    assert all(
        "mara" not in row["character_ids"]
        for section in ("beats", "scene_plans")
        for row in plan[section]
    )
    assert all(row["point_of_view_character_id"] != "mara" for row in plan["scene_plans"])
