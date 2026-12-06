"""Precise human replacements and protected text across writer passes."""

from uuid import uuid4

import pytest
from open_hollywood_api.services.draft_comparison import compare_prose
from open_hollywood_api.services.draft_passages import (
    DraftError,
    PassageAnchor,
    PassageEdit,
    ProtectedWording,
    WriterPassage,
    replace_passage,
    restore_wording,
)


def test_duplicate_passage_unicode_and_overlapping_edits() -> None:
    original = "🌒 Again. Again."
    anchor = PassageAnchor(
        draft_id=uuid4(), scene_version_id=uuid4(), start=9, end=15, quote="Again."
    )
    edit = PassageEdit(passage=anchor, replacement="Come home.")
    updated, locks = replace_passage(original, edit, [])
    assert updated == "🌒 Again. Come home."
    assert locks == [ProtectedWording(start=9, text="Come home.")]
    inside = anchor.model_copy(update={"start": 14, "end": 18, "quote": "home"})
    updated, locks = replace_passage(
        updated, PassageEdit(passage=inside, replacement="back"), locks
    )
    assert updated == "🌒 Again. Come back."
    assert locks == [ProtectedWording(start=9, text="Come back.")]


def test_only_the_marked_occurrence_is_protected() -> None:
    passage = WriterPassage(
        start=9,
        text="Again.",
        marker="[[KEEP_1]]",
        unique_in_source=False,
        preceding_text="🌒 Again. ",
        following_text="",
    )
    result, locks = restore_wording("This time, [[KEEP_1]]", [passage])
    assert result == "This time, Again."
    assert result[locks[0].start :] == passage.text
    for ambiguous in ("Again.", "Again. Again.", "[[KEEP_1]][[KEEP_1]]", "Still here."):
        with pytest.raises(DraftError, match="marker"):
            restore_wording(ambiguous, [passage])


def test_comparison_marks_changes_around_a_selected_passage_in_the_same_paragraph() -> None:
    before = "🌒 Wait. Wait. The ferry arrived."
    after = "🌒 Wait. Stay. The train arrived."
    start = before.rindex("Wait")
    blocks = compare_prose(before, after, spans=[(start, start + 5)], scoped=True)
    additions = {b.paragraphs[0]: b.scope for b in blocks if b.kind == "added"}
    assert additions == {"Stay": "selected", "train": "outside"}
    assert "".join(b.paragraphs[0] for b in blocks if b.kind != "removed") == after
    boundary = compare_prose(before, "At dusk, " + before, spans=[(0, 1)], scoped=True)
    assert boundary[0].scope == "boundary"
