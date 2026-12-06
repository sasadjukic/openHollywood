"""Compare manuscript text against the passages directed on its source draft."""

import re
from difflib import SequenceMatcher
from typing import Literal

from pydantic import BaseModel

from open_hollywood_api.services.draft_passages import PassageEdit

type Scope = Literal["selected", "outside", "boundary"]
type Span = tuple[int, int]


class ParagraphChange(BaseModel):
    kind: Literal["kept", "removed", "added"]
    paragraphs: list[str]
    scope: Scope | None = None


def _scope(start: int, end: int, spans: list[Span]) -> Scope:
    if start == end:
        if any(lo < start < hi for lo, hi in spans):
            return "selected"
        if any(start in (lo, hi) for lo, hi in spans):
            return "boundary"
    elif any(lo <= start and end <= hi for lo, hi in spans):
        return "selected"
    elif any(start < hi and end > lo for lo, hi in spans):
        return "boundary"
    return "outside"


def compare_prose(
    before: str, after: str, *, spans: list[Span], scoped: bool, edit: PassageEdit | None = None
) -> list[ParagraphChange]:
    if edit:
        p = edit.passage
        return [
            block
            for block in (
                ParagraphChange(kind="kept", paragraphs=[before[: p.start]]),
                ParagraphChange(kind="removed", paragraphs=[p.quote], scope="selected"),
                ParagraphChange(kind="added", paragraphs=[edit.replacement], scope="selected"),
                ParagraphChange(kind="kept", paragraphs=[before[p.end :]]),
            )
            if any(block.paragraphs)
        ]

    # Preserve the familiar paragraph comparison for scenes with no selected passages.
    if not spans or before == after:
        old, new = before.splitlines(), after.splitlines()
        matcher = SequenceMatcher(None, old, new, autojunk=False)
        offsets: list[int] = []
    else:
        pattern = r"\w+|[^\w\s]|\s+"
        tokens = list(re.finditer(pattern, before))
        old, new = [m[0] for m in tokens], re.findall(pattern, after)
        offsets = [m.start() for m in tokens] + [len(before)]
        matcher = SequenceMatcher(str.isspace, old, new, autojunk=False)

    result = []

    def fragments(parts: list[str]) -> list[str]:
        return ["".join(parts)] if offsets else parts

    for op, i, j, k, end in matcher.get_opcodes():
        scope: Scope | None = "outside" if scoped else None
        if offsets:
            scope = _scope(offsets[i], offsets[j], spans)
        if op == "equal":
            result.append(ParagraphChange(kind="kept", paragraphs=fragments(old[i:j])))
        if op in ("delete", "replace"):
            result.append(
                ParagraphChange(kind="removed", paragraphs=fragments(old[i:j]), scope=scope)
            )
        if op in ("insert", "replace"):
            result.append(
                ParagraphChange(kind="added", paragraphs=fragments(new[k:end]), scope=scope)
            )
    return result
