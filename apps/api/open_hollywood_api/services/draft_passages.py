"""Version-bound selections and verbatim wording in manuscript drafts."""

from typing import Annotated, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DraftError(ValueError):
    """The specified completed draft or request cannot be used."""


class PassageAnchor(BaseModel):
    """Offsets are Unicode code points in the saved scene, with an exclusive end."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    draft_id: UUID
    scene_version_id: UUID
    start: Annotated[int, Field(ge=0, strict=True)]
    end: Annotated[int, Field(gt=0, strict=True)]
    quote: Annotated[str, Field(min_length=1)]

    @model_validator(mode="after")
    def check_length(self) -> Self:
        if self.end - self.start != len(self.quote) or not self.quote.strip():
            raise ValueError("Select a passage of prose within one scene.")
        return self


class PassageEdit(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    passage: PassageAnchor
    replacement: Annotated[str, Field(min_length=1)]
    changes_fact: bool = False


class ProtectedWording(BaseModel):
    start: int
    text: str

    def check(self, prose: str) -> None:
        if not prose.startswith(self.text, self.start):
            raise DraftError("The protected passage does not match its saved scene.")


class WriterPassage(ProtectedWording):
    marker: str
    unique_in_source: bool
    preceding_text: str
    following_text: str


def restore_wording(
    prose: str, passages: list[WriterPassage]
) -> tuple[str, list[ProtectedWording]]:
    """Materialize protected spans before the critic, bible or exporter can see the draft."""
    cursor = 0
    result = ""
    locations = []
    for p in passages:
        literal = p.marker
        if literal not in prose and p.unique_in_source:
            literal = p.text
        pos = prose.find(literal)
        if pos < cursor or prose.find(literal, pos + 1) >= 0:
            raise DraftError(
                f"Return the protected passage marker {p.marker} once, in source order."
            )
        result += prose[cursor:pos]
        locations.append(ProtectedWording(start=len(result), text=p.text))
        result += p.text
        cursor = pos + len(literal)
    result += prose[cursor:]
    if result.strip() != result:
        raise DraftError("Keep protected passage whitespace inside the scene.")
    return result, locations


def replace_passage(
    prose: str, edit: PassageEdit, protected: list[ProtectedWording]
) -> tuple[str, list[ProtectedWording]]:
    start, end = edit.passage.start, edit.passage.end
    updated = prose[:start] + edit.replacement + prose[end:]
    if not edit.replacement.strip() or updated.strip() != updated or updated == prose:
        raise DraftError("Enter new wording and keep the scene’s outer edges free of whitespace.")
    delta = len(updated) - len(prose)
    ranges = [(start, end + delta)]
    for item in protected:
        item.check(prose)
        left = item.start
        right = left + len(item.text)
        if right <= start:
            ranges.append((left, right))
        elif left >= end:
            ranges.append((left + delta, right + delta))
        else:
            ranges.append((min(left, start), max(right, end) + delta))
    merged: list[tuple[int, int]] = []
    for left, right in sorted(ranges):
        if merged and left < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], right))
        else:
            merged.append((left, right))
    return updated, [
        ProtectedWording(start=left, text=updated[left:right]) for left, right in merged
    ]
