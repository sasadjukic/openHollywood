"""Compare manuscript text against the passages directed on its source draft."""

import re
from difflib import SequenceMatcher
from itertools import groupby
from typing import Literal

from pydantic import BaseModel

from open_hollywood_api.services.draft_passages import PassageEdit

type Scope = Literal["selected", "outside", "boundary"]
type Span = tuple[int, int]


class ParagraphChange(BaseModel):
    kind: Literal["kept", "removed", "added", "typography"]
    paragraphs: list[str]
    previous_paragraphs: list[str] | None = None
    scope: Scope | None = None


_EQUIVALENTS = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "\u00a0": " "})


def typography_key(text: str) -> str:
    return text.translate(_EQUIVALENTS)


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
        if p.quote != edit.replacement and typography_key(p.quote) == typography_key(
            edit.replacement
        ):
            return [
                block
                for block in (
                    ParagraphChange(kind="kept", paragraphs=[before[: p.start]]),
                    ParagraphChange(
                        kind="typography",
                        previous_paragraphs=[p.quote],
                        paragraphs=[edit.replacement],
                        scope="selected",
                    ),
                    ParagraphChange(kind="kept", paragraphs=[before[p.end :]]),
                )
                if any(block.paragraphs)
            ]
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

    if not spans and before != after and typography_key(before) == typography_key(after):
        return [
            ParagraphChange(
                kind="typography",
                previous_paragraphs=[before],
                paragraphs=[after],
                scope="outside" if scoped else None,
            )
        ]

    # Preserve the familiar paragraph comparison for scenes with no selected passages.
    if not spans or before == after:
        old, new = before.splitlines(), after.splitlines()
        offsets: list[int] = []
    else:
        pattern = r"\w+|[^\w\s]|\s+"
        tokens = list(re.finditer(pattern, before))
        old, new = [m[0] for m in tokens], re.findall(pattern, after)
        offsets = [m.start() for m in tokens] + [len(before)]
    matcher = SequenceMatcher(
        str.isspace if offsets else None,
        list(map(typography_key, old)),
        list(map(typography_key, new)),
        autojunk=False,
    )

    result = []

    def fragments(parts: list[str]) -> list[str]:
        return ["".join(parts)] if offsets else parts

    for op, i, j, k, end in matcher.get_opcodes():
        scope: Scope | None = "outside" if scoped else None
        if offsets:
            scope = _scope(offsets[i], offsets[j], spans)
        if op == "equal":
            for cosmetic, group in groupby(range(i, j), key=lambda n: old[n] != new[k + n - i]):
                indices = list(group)
                a, b = indices[0], indices[-1] + 1
                result.append(
                    ParagraphChange(
                        kind="typography" if cosmetic else "kept",
                        paragraphs=fragments(new[k + a - i : k + b - i]),
                        previous_paragraphs=fragments(old[a:b]) if cosmetic else None,
                        scope=(_scope(offsets[a], offsets[b], spans) if offsets else scope)
                        if cosmetic
                        else None,
                    )
                )
        if op in ("delete", "replace"):
            result.append(
                ParagraphChange(kind="removed", paragraphs=fragments(old[i:j]), scope=scope)
            )
        if op in ("insert", "replace"):
            result.append(
                ParagraphChange(kind="added", paragraphs=fragments(new[k:end]), scope=scope)
            )
    return result
