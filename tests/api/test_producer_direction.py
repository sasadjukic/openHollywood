"""Producer-facing checks at blueprint review, scene acceptance, and comparison."""

from copy import deepcopy
from dataclasses import replace
from typing import Any

from open_hollywood_api.services.draft_comparison import compare_prose
from open_hollywood_api.services.producer_direction import (
    LinkedDetail,
    changes,
    opening_warning,
    review_warnings,
    scene_checks,
)
from open_hollywood_api.services.production_model_executor import _continuity_requirement_catalogs

from tests.evaluations.test_agentic_production import _v17_catalog_test_execution


def _marked(detail: LinkedDetail) -> list[str]:
    return [detail.text[a:b] for a, b in detail.highlights]


def _blueprint() -> dict[str, Any]:
    return {
        "characters": [{"id": n.lower(), "name": n} for n in ["Ari", "Bo", "Cam"]],
        "beats": [{"id": "last", "title": "Departure", "summary": "Ari leaves town."}],
        "scene_plans": [
            {
                "id": "meeting",
                "title": "Meeting",
                "scene_number": 1,
                "beat_ids": [],
                "entry_state": "The courier is already inside.",
                "outcome": "The bell rings.",
            },
            {
                "id": "farewell",
                "title": "Farewell",
                "scene_number": 2,
                "beat_ids": ["last"],
                "character_ids": ["ari", "bo", "cam"],
                "outcome": "Ari leaves town.",
                "continuity_requirements": ["Return the ticket."],
            },
        ],
        "proposed_ending": "Ari leaves town.",
    }


def test_changed_finale_flags_conflicts_and_checks_each_requested_role_only_in_finale() -> None:
    old = _blueprint()
    assert not review_warnings(old, old)
    new = deepcopy(old)
    new["scene_plans"][-1].update(
        outcome="Ari stays behind.", conflict="Ari, Bo and Cam each refuse to sign."
    )
    warnings = review_warnings(old, new)
    assert len(warnings) == 1 and warnings[0].direction.text == "Ari stays behind."
    assert {w.label for w in warnings[0].related} == {"Proposed ending", "Beat · Departure"}
    assert review_warnings(new, new) == warnings
    by_scene = changes(old, new)
    assert list(by_scene) == ["farewell"]
    assert [
        text.split("'")[0]
        for k, text in by_scene["farewell"].items()
        if k.startswith("event_role_")
    ] == ["Show Ari", "Show Bo", "Show Cam"]
    aligned = deepcopy(new)
    aligned["beats"][0]["summary"] = aligned["proposed_ending"] = "Ari stays behind."
    assert not review_warnings(aligned, aligned)


def test_opposing_phrases_are_marked_on_both_sides_and_context_is_plain() -> None:
    plan = _blueprint()
    last = plan["scene_plans"][-1]
    last["outcome"] = "🌧 At dawn, Ari quietly exits. Cam leaves town."
    last["continuity_requirements"] = ["The porter stays behind."]
    plan["beats"][0]["summary"] = "The bell rings. Ari stays behind."
    (warning,) = review_warnings(plan, plan)
    assert warning.kind == "possible_conflict"
    assert _marked(warning.direction) == ["Ari quietly exits"]
    assert {d.label: _marked(d) for d in warning.related} == {
        "Beat · Departure": ["Ari stays behind"],
        "Also check · Continuity requirement": [],
        "Also check · Proposed ending": [],
    }


def test_linked_review_marks_only_revised_sentences_in_scenes_and_beats() -> None:
    old = _blueprint()
    old["scene_plans"][-1]["summary"] = old["beats"][0]["summary"] = "Bo yawns. Cam smiles."
    for table in ["scene_plans", "beats"]:
        new = deepcopy(old)
        new[table][-1]["summary"] = "Bo yawns. Cam nods."
        (warning,) = review_warnings(old, new)
        assert warning.kind == "linked_check"
        assert _marked(warning.direction) == ["Cam nods."]
        assert not any(d.highlights for d in warning.related)


def test_linked_revision_is_traceable_and_removed_instructions_are_not_reapplied() -> None:
    old = _blueprint()
    new = deepcopy(old)
    new["beats"][0]["summary"] = "A new letter arrives."
    new["scene_plans"][-1]["continuity_requirements"] = []
    delta = changes(old, new)["farewell"]
    assert delta == {"beat_1_summary": "A new letter arrives."}
    warnings = review_warnings(old, new)
    assert warnings[0].related[0].label == "Scene result"


def test_locations_are_checked_even_before_an_edit() -> None:
    plan = _blueprint()
    plan["locations"] = [{"id": "pier", "name": "Pier"}, {"id": "hall", "name": "Town hall"}]
    plan["scene_plans"][-1]["location_id"] = "pier"
    plan["beats"][0]["location_id"] = "hall"
    warnings = review_warnings(plan, plan)
    assert len(warnings) == 1 and warnings[0].direction.text == "Pier"
    assert warnings[0].related[0].text == "Town hall"
    assert warnings[0].kind == "possible_conflict"
    assert _marked(warnings[0].direction) == ["Pier"]
    assert _marked(warnings[0].related[0]) == ["Town hall"]
    plan["beats"][0]["location_id"] = "pier"
    assert not review_warnings(plan, plan)


def test_coverage_reuses_the_conflict_id_and_audits_each_role_separately() -> None:
    before = _blueprint()
    after = deepcopy(before)
    scene = after["scene_plans"][-1]
    scene["conflict"] = "Ari, Bo and Cam each refuse to sign."
    checks = scene_checks(
        changes(before, after)["farewell"],
        {"preserve": "Keep the bell.", "whole_story_notes": ["Give the story a lighter tone."]},
    )
    execution = replace(
        _v17_catalog_test_execution(),
        unit_number=2,
        unit_count=2,
        inputs=({"artifact_kind": "scene_plan", "content": {**scene, "required_elements": []}},),
        producer_checks=checks,
    )
    catalog, _ = _continuity_requirement_catalogs(execution)
    entries = {row["id"]: row for row in catalog}
    assert sum(row["text"] == scene["conflict"] for row in catalog) == 1
    assert entries["scene_plan_conflict"]["enforcement"] == "producer"
    assert entries["producer_event_role_3"]["companion_requirement_ids"] == ["scene_plan_conflict"]
    assert entries["producer_event_role_3"]["producer_scope"] == "scene"
    assert entries["producer_keep"]["producer_scope"] == "source_keep"
    assert entries["producer_story_note_1"]["producer_scope"] == "whole_story"


def test_keep_request_references_original_opening_and_planned_entry() -> None:
    old = _blueprint()
    prose = "The courier rings a silver bell outside.\n\nOnly then does she go inside."
    keep = "Keep the silver bell outside."
    warning = opening_warning(old, keep, prose)
    assert warning and warning.direction.text == keep
    assert warning.kind == "opening_check"
    assert _marked(warning.direction) == [keep]
    assert warning.related[0].text == prose.splitlines()[0]
    assert warning.related[-1].text == old["scene_plans"][0]["entry_state"]
    assert opening_warning(old, "Keep the final goodbye.", prose) is None
    multi = opening_warning(old, keep, "A rook watches. The courier rings a silver bell outside.")
    assert multi and _marked(multi.related[0]) == ["The courier rings a silver bell outside."]
    packet = {
        "preserve": keep,
        "scene_notes": ["Change the greeting."],
        "passage_notes": [
            {"intent": "example", "text": "Hello again.", "passage": {"quote": "Good day."}}
        ],
    }
    checks = scene_checks({}, packet)
    assert checks["keep"].endswith(keep) and "placement" in checks["keep"]
    assert checks["note_1"] == "Change the greeting."
    assert "example" in checks["passage_1"] and "Good day." in checks["passage_1"]


def test_typography_keeps_both_versions_and_real_changes_visible() -> None:
    before = '"We left," she said.\n\nNorth?'
    after = "“We left,” she said.\n\nNorth!"
    blocks = compare_prose(before, after, scoped=False, spans=[])
    assert [(b.kind, b.paragraphs) for b in blocks] == [
        ("typography", ["“We left,” she said."]),
        ("kept", [""]),
        ("removed", ["North?"]),
        ("added", ["North!"]),
    ]
    assert blocks[0].previous_paragraphs == ['"We left," she said.']
    before = "a sailor's bell"
    after = "a sailor’s\u00a0bell"
    assert [b.kind for b in compare_prose(before, after, scoped=False, spans=[])] == ["typography"]
    selected = compare_prose(before, after, scoped=True, spans=[(2, 10)])
    assert any(b.kind == "typography" and b.scope == "selected" for b in selected)
    assert not any(b.kind in {"removed", "added"} for b in selected)
    for substantive in ["a sailors bell", "A sailor's bell", "a sailor's-bell"]:
        assert any(
            b.kind == "added" for b in compare_prose(before, substantive, scoped=False, spans=[])
        )


def test_typographic_plan_edits_do_not_impose_new_story_requirements() -> None:
    before = _blueprint()
    before["scene_plans"][-1].update(conflict="Ari's letter.", required_elements=['"Hello."'])
    after = deepcopy(before)
    after["scene_plans"][-1].update(conflict="Ari’s letter.", required_elements=["“Hello.”"])
    assert changes(before, after) == {}
    assert not review_warnings(before, after)
