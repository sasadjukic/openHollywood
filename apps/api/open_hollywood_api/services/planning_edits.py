"""Field-level producer changes to the planning content inside one immutable blueprint."""

from typing import Annotated, Any, Literal, Self
from uuid import UUID

from open_hollywood_engine.artifacts import ARTIFACT_SCHEMAS, ArtifactKind, StoryBlueprint
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    ValidationError,
    model_validator,
)

COLLECTIONS = {
    "characters": ArtifactKind.CHARACTER,
    "relationships": ArtifactKind.RELATIONSHIP,
    "locations": ArtifactKind.LOCATION,
    "world_rules": ArtifactKind.WORLD_RULE,
    "beats": ArtifactKind.BEAT,
    "scene_plans": ArtifactKind.SCENE_PLAN,
}
SPECIALIST_KINDS = {
    ArtifactKind.CHARACTER,
    ArtifactKind.RELATIONSHIP,
    ArtifactKind.LOCATION,
    ArtifactKind.WORLD_RULE,
}
type PlanningText = Annotated[str, Field(max_length=10_000)]
type PlanningValue = (
    PlanningText
    | Annotated[list[PlanningText], Field(max_length=200)]
    | StrictInt
    | StrictBool
    | None
)


class PlanningField(BaseModel):
    """Address a planning field by its stable story ID."""

    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)
    section: Literal[
        "characters",
        "relationships",
        "locations",
        "world_rules",
        "beats",
        "scene_plans",
        "world_summary",
        "proposed_ending",
    ]
    item_id: str | None = Field(default=None, min_length=1, max_length=200)
    field: str = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def editable_field(self) -> Self:
        if self.section in {"world_summary", "proposed_ending"}:
            if self.item_id is None and self.field == self.section:
                return self
        elif (
            self.item_id
            and self.field not in {"id", "sequence", "scene_number"}
            and self.field in ARTIFACT_SCHEMAS[COLLECTIONS[self.section]].model_fields
        ):
            return self
        raise ValueError("Choose an editable planning field.")

    def item(self, content: dict[str, Any]) -> dict[str, Any]:
        if self.section in {"world_summary", "proposed_ending"}:
            return content
        for item in content[self.section]:
            if item["id"] == self.item_id:
                return dict(item)
        raise ValueError(f"{self.section}: the reviewed item {self.item_id!r} is missing.")

    def replace(self, content: dict[str, Any], value: Any) -> dict[str, Any]:
        if self.section in {"world_summary", "proposed_ending"}:
            return {**content, self.field: value}
        changed = {**self.item(content), self.field: value}
        return {
            **content,
            self.section: [
                changed if item["id"] == self.item_id else item for item in content[self.section]
            ],
        }

    def validate_edit(self, content: dict[str, Any], value: PlanningValue) -> dict[str, Any]:
        updated = self.replace(content, value)
        try:
            StoryBlueprint.model_validate(updated)
        except ValidationError as error:
            message = error.errors(include_input=False, include_url=False)[0]["msg"]
            raise ValueError(f"{self.field.replace('_', ' ')}: {message}") from error
        return updated


class BlueprintPlanningEdit(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)
    interrupt_id: str = Field(min_length=1, max_length=200)
    parent_version_id: UUID
    target: PlanningField
    value: PlanningValue


def checked_source_field(kind: str, content: dict[str, Any], field: str) -> PlanningField:
    for section, artifact_kind in COLLECTIONS.items():
        if artifact_kind == kind and artifact_kind in SPECIALIST_KINDS:
            return PlanningField.model_validate(
                {"section": section, "item_id": content["id"], "field": field}
            )
    raise ValueError("Choose a character, relationship, location or world rule.")
