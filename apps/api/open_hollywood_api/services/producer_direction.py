"""Trace scene direction to immutable blueprint versions and review linked planning details."""

import re
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from open_hollywood_api.persistence.models import ArtifactVersion
from open_hollywood_api.services.blueprint_review import edit_event
from open_hollywood_api.services.draft_comparison import typography_key


class LinkedDetail(BaseModel):
    label: str
    text: str
    highlights: list[tuple[int, int]] = Field(
        default_factory=list,
        description="Non-overlapping half-open Unicode code point ranges in the original text.",
    )


class BlueprintWarning(BaseModel):
    kind: Literal["opening_check", "linked_check", "possible_conflict"]
    scene: str
    reason: str
    direction: LinkedDetail
    related: list[LinkedDetail]


def _clauses(text: str) -> list[tuple[int, int]]:
    return [m.span() for m in re.finditer(r"[^\s.!?;][^.!?;\n]*[.!?;]*", text)]


def _opening_detail(label: str, text: str, terms: set[str]) -> LinkedDetail:
    clauses = _clauses(text)
    # Prefer the clause that mentions the keep instruction. Otherwise show the entry itself.
    best = max(
        clauses,
        key=lambda span: len(
            terms.intersection(re.findall(r"[a-z]{3,}", text[slice(*span)].lower()))
        ),
        default=None,
    )
    return LinkedDetail(label=label, text=text, highlights=[best] if best else [])


_FIELDS = (
    "summary",
    "conflict",
    "turning_point",
    "outcome",
    "exit_state",
    "entry_state",
    "time_context",
    "goal",
    "purpose",
    "required_elements",
    "continuity_requirements",
)


def planning_basis(
    session: Session, version: ArtifactVersion, branch: dict[str, Any]
) -> ArtifactVersion:
    """Use the source blueprint, including edits already present on a reopened human version."""
    base = version
    if branch:
        source = session.get(ArtifactVersion, UUID(branch["source_blueprint_version_id"]))
        if (
            not source
            or source.artifact.project_id != version.artifact.project_id
            or source.artifact.artifact_type != version.artifact.artifact_type
        ):
            raise ValueError("The source blueprint for this direction is unavailable.")
        base = source
    while base.parent_version_id:
        if invocation := base.created_by_invocation:
            # An artifact's chronological predecessor may belong to a sibling attempt.
            # Only a reviewed parent explicitly passed to this integration is a revision.
            if not any(v.id == base.parent_version_id for v in invocation.input_versions):
                break
        else:
            event = edit_event(session, base.id)
            if not event or event.payload.get("parent_version_id") != str(base.parent_version_id):
                break
        parent = base.parent_version
        if parent is None or parent.artifact_id != base.artifact_id:
            break
        base = parent
    return base


def changes(before: dict[str, Any], after: dict[str, Any]) -> dict[str, dict[str, str]]:
    """Only new, affirmative obligations belong to the revised assignment."""
    old = {s["id"]: s for s in before.get("scene_plans", [])}
    old_beats = {b["id"]: b for b in before.get("beats", [])}
    beats = {b["id"]: b for b in after.get("beats", [])}
    names = {p["id"]: p["name"] for plan in (before, after) for p in plan.get("characters", [])}
    locations = {p["id"]: p["name"] for p in after.get("locations", [])}
    result = {}
    for scene in after.get("scene_plans", []):
        items = {}
        previous = old.get(scene["id"], {})
        old_cast = previous.get("character_ids", [])
        new_cast = scene.get("character_ids", [])
        for i, identifier in enumerate(new_cast, 1):
            if identifier not in old_cast:
                items[f"participant_{i}"] = (
                    f"{names.get(identifier, identifier)} participates in this scene."
                )
        for i, identifier in enumerate(old_cast, 1):
            if identifier not in new_cast:
                items[f"removed_participant_{i}"] = (
                    f"{names.get(identifier, identifier)} no longer participates in this scene."
                )
        if (place := scene.get("location_id")) and place != previous.get("location_id"):
            items["location"] = f"Set this scene in {locations.get(place, place)}."
        if (pov := scene.get("point_of_view_character_id")) and pov != previous.get(
            "point_of_view_character_id"
        ):
            items["viewpoint"] = f"Tell this scene from the viewpoint of {names.get(pov, pov)}."
        for field in _FIELDS:
            value, prior = scene.get(field), previous.get(field)
            if value == prior:
                continue
            if isinstance(value, list):
                for i, text in enumerate(value, 1):
                    if text and typography_key(text) not in {
                        typography_key(t) for t in prior or []
                    }:
                        items[f"{field}_{i}"] = text
            elif (
                isinstance(value, str)
                and value.strip()
                and typography_key(value) != typography_key(prior or "")
            ):
                items[field] = value
        for i, beat_id in enumerate(scene.get("beat_ids", []), 1):
            beat = beats.get(beat_id, {})
            for field in ("summary", "purpose", "cause", "effect"):
                if (text := beat.get(field)) and (
                    beat_id not in previous.get("beat_ids", [])
                    or typography_key(text)
                    != typography_key(old_beats.get(beat_id, {}).get(field) or "")
                ):
                    items[f"beat_{i}_{field}"] = text
        # A multi-character event can reach its intended outcome with one role missing.
        # Ask for separate evidence of the roles explicitly named in the producer's edit.
        event_field = "conflict" if "conflict" in items else "summary"
        if event := items.get(event_field):
            cast = [names[identifier] for identifier in new_cast if identifier in names]
            named = [
                name
                for name in cast
                if any(
                    re.search(rf"\b{re.escape(part)}\b", event, re.I)
                    for part in name.split()
                    if part.casefold().strip(".") not in {"the", "a", "an", "mr", "ms", "mrs", "dr"}
                    if sum(part.casefold() in n.casefold().split() for n in cast) == 1
                )
            ]
            if len(named) >= 2:
                for i, name in enumerate(named, 1):
                    items[f"event_role_{i}"] = (
                        f"Show {name}'s requested role in the revised scene {event_field}."
                    )
        if (
            scene == after["scene_plans"][-1]
            and (ending := after.get("proposed_ending"))
            and typography_key(ending) != typography_key(before.get("proposed_ending") or "")
        ):
            items["proposed_ending"] = ending
        if items:
            result[scene["id"]] = items
    return result


def scene_checks(fields: dict[str, str], packet: dict[str, Any]) -> dict[str, str]:
    """Give each applicable instruction a stable key for evidence and repair."""
    checks = dict(fields)
    for i, text in enumerate(packet.get("scene_notes", []), 1):
        checks[f"note_{i}"] = text
    for i, note in enumerate(packet.get("passage_notes", []), 1):
        instruction = (
            "Use this example for the intended effect"
            if note["intent"] == "example"
            else "Apply this note"
        )
        checks[f"passage_{i}"] = (
            f"{instruction} at the source passage {note['passage']['quote']!r}. "
            f"The producer wrote {note['text']!r}."
        )
    for i, text in enumerate(packet.get("whole_story_notes", []), 1):
        checks[f"story_note_{i}"] = (
            f"Apply the producer's direction {text!r} wherever it affects this scene."
        )
    for i, text in enumerate(
        packet.get("related_scene_notes", []), len(packet.get("whole_story_notes", [])) + 1
    ):
        checks[f"story_note_{i}"] = (
            f"Check this scene's setup, knowledge, motivation and payoff for {text!r}. "
            "Keep the requested event in its assigned scene. Explain if this scene is unaffected."
        )
    if keep := packet.get("preserve"):
        checks["keep"] = (
            "Preserve the following in this scene wherever it occurs in the source, including "
            "participants, wording if requested, and its placement in the sequence. " + keep
        )
    return checks


def opening_warning(plan: dict[str, Any], keep: str, prose: str) -> BlueprintWarning | None:
    """Surface the source opening beside the planned entry when keep wording points there."""
    if not keep or not prose or not plan.get("scene_plans"):
        return None
    scene = plan["scene_plans"][0]
    ignored = {
        "the",
        "and",
        "for",
        "she",
        "her",
        "him",
        "his",
        "has",
        "was",
        "but",
        "keep",
        "preserve",
        "retain",
        "with",
        "when",
        "where",
        "from",
        "they",
        "that",
        "this",
        "their",
        "scene",
        "opening",
        "first",
        "unchanged",
        "include",
        "exchange",
        "before",
        "after",
        "story",
        "please",
    }
    ignored.update(word.lower() for p in plan.get("characters", []) for word in p["name"].split())
    terms = {word for word in re.findall(r"[a-z]{3,}", keep.lower()) if word not in ignored}
    paragraphs = [p for p in prose.splitlines() if p.strip()]
    if not paragraphs:
        return None
    # Show an excerpt only when the producer names it or its specific wording matches.
    early = paragraphs[: max(1, (len(paragraphs) + 2) // 3)]
    scores = [len(terms.intersection(re.findall(r"[a-z]{3,}", p.lower()))) for p in early]
    if max(scores) < 2 and not re.search(r"\b(opening|first scene|first paragraph)\b", keep, re.I):
        return None
    excerpt = early[scores.index(max(scores))] if max(scores) else early[0]
    related = [_opening_detail("Source opening", early[0], terms)]
    if excerpt != early[0]:
        related.append(_opening_detail("Source passage", excerpt, terms))
    related.append(_opening_detail("Planned entry", scene["entry_state"], terms))
    return BlueprintWarning(
        kind="opening_check",
        scene=f"Scene {scene['scene_number']} · {scene['title']}",
        reason="Check that the planned entry leaves room for what you want to keep in the opening.",
        direction=_opening_detail("Keep instruction", keep, terms),
        related=related,
    )


def frozen_plan(
    session: Session, version: ArtifactVersion, branch: dict[str, Any]
) -> dict[str, Any]:
    base = planning_basis(session, version, branch)
    if base.id == version.id or not (by_scene := changes(base.content, version.content)):
        return {}
    return {
        "basis_version_id": str(base.id),
        "approved_version_id": str(version.id),
        "by_scene": by_scene,
    }


def _disposition(text: str, name: str) -> tuple[set[str], set[tuple[int, int]]]:
    matches = list(
        re.finditer(
            rf"\b{re.escape(name)}\s+(?:(?!not\b|never\b)\w+ly\s+)?"
            r"((?:stays?|remains?) (?:behind|in|inside|at|with|beside|alongside)\b|"
            r"leaves? (?:alone|town|the (?:room|building|town))\b|rides? (?:away|out)\b|"
            r"(?:exits?|departs?)\b)",
            text,
            re.I,
        )
    )
    return (
        {"stay" if m[1].lower().startswith(("stay", "remain")) else "depart" for m in matches},
        {m.span() for m in matches},
    )


def _opposing_ranges(
    outcome: str, text: str, names: set[str]
) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    left: set[tuple[int, int]] = set()
    right: set[tuple[int, int]] = set()
    for name in names:
        a, a_ranges = _disposition(outcome, name)
        b, b_ranges = _disposition(text, name)
        if len(a) == len(b) == 1 and a != b:
            left.update(a_ranges)
            right.update(b_ranges)
    return left, right


def review_warnings(before: dict[str, Any], after: dict[str, Any]) -> list[BlueprintWarning]:
    """Flag changed scene commitments whose linked instructions still carry the prior wording.

    These are comparisons for the producer, not semantic verdicts. Never block approval.
    """
    directions = changes(before, after)
    old_scenes = {s["id"]: s for s in before.get("scene_plans", [])}
    old_beats = {b["id"]: b for b in before.get("beats", [])}
    beats = {b["id"]: b for b in after.get("beats", [])}
    warnings = []
    for scene in after.get("scene_plans", []):
        fields = directions.get(scene["id"], {})
        prior = old_scenes.get(scene["id"])
        field = next(
            (
                k
                for k in (
                    "outcome",
                    "exit_state",
                    "turning_point",
                    "summary",
                    "conflict",
                    "entry_state",
                )
                if k in fields
            ),
            next(iter(fields), None),
        )
        if not prior:
            continue
        linked: list[LinkedDetail] = []
        current: list[LinkedDetail] = []
        location_names = {loc["id"]: loc["name"] for loc in after.get("locations", [])}
        other_places = []
        for beat_id in scene.get("beat_ids", []):
            b = beats.get(beat_id, {})
            if (
                (place := b.get("location_id"))
                and scene.get("location_id")
                and place != scene["location_id"]
            ):
                place_name = location_names.get(place, place)
                other_places.append(
                    LinkedDetail(
                        label=f"Beat · {b.get('title', beat_id)}",
                        text=place_name,
                        highlights=[(0, len(place_name))],
                    )
                )
            if text := b.get("summary"):
                current.append(LinkedDetail(label=f"Beat · {b.get('title', beat_id)}", text=text))
                if text == old_beats.get(beat_id, {}).get("summary"):
                    linked.append(current[-1])
        for text in scene.get("continuity_requirements", []):
            current.append(LinkedDetail(label="Continuity requirement", text=text))
            if text in prior.get("continuity_requirements", []):
                linked.append(current[-1])
        if scene == after["scene_plans"][-1] and (ending := after.get("proposed_ending")):
            current.append(LinkedDetail(label="Proposed ending", text=ending))
            if ending == before.get("proposed_ending"):
                linked.append(current[-1])
        if other_places:
            scene_place = location_names.get(scene["location_id"], scene["location_id"])
            warnings.append(
                BlueprintWarning(
                    kind="possible_conflict",
                    scene=f"Scene {scene['scene_number']} · {scene['title']}",
                    reason=(
                        "The scene and a linked beat name different locations. "
                        "Check whether the move is intentional."
                    ),
                    direction=LinkedDetail(
                        label="Scene location",
                        text=scene_place,
                        highlights=[(0, len(scene_place))],
                    ),
                    related=other_places,
                )
            )
        # Even a first blueprint can give a named character incompatible final dispositions.
        # Limit this to a scene's result and linked facts about that result.
        outcome = str(scene.get("outcome") or scene.get("exit_state") or "")
        names = {
            part
            for person in after.get("characters", [])
            for part in [str(person.get("name", "")).split(" ")[0]]
            if part
        }
        opposites = []
        outcome_ranges: set[tuple[int, int]] = set()
        for detail in current:
            left, right = _opposing_ranges(outcome, detail.text, names)
            if right:
                outcome_ranges.update(left)
                opposites.append(detail.model_copy(update={"highlights": sorted(right)}))
        if opposites:
            context = [
                LinkedDetail(label=f"Also check · {d.label}", text=d.text)
                for d in linked
                if not any(d.label == other.label and d.text == other.text for other in opposites)
                and re.search(
                    r"\b(?:stays?|remains?|leaves?|rides?|exits?|departs?)\b", d.text, re.I
                )
            ]
            warnings.append(
                BlueprintWarning(
                    kind="possible_conflict",
                    scene=f"Scene {scene['scene_number']} · {scene['title']}",
                    reason=(
                        "The scene result and these details appear to disagree "
                        "about who stays or leaves."
                    ),
                    direction=LinkedDetail(
                        label="Scene result", text=outcome, highlights=sorted(outcome_ranges)
                    ),
                    related=[*opposites, *context],
                )
            )
        elif field and linked:
            if field.startswith("beat_") or field == "proposed_ending":
                linked.insert(0, LinkedDetail(label="Scene result", text=outcome))
            linked = [d for d in linked if d.text != fields[field]]
            if not linked:
                continue
            # This check flags a dependency, not a contradiction. Only mark the revised
            # direction. A linked, unchanged paragraph may be entirely compatible.
            text = fields[field]
            if field == "proposed_ending":
                previous = before.get(field)
            elif beat_field := re.fullmatch(r"beat_(\d+)_(summary|purpose|cause|effect)", field):
                beat_id = scene["beat_ids"][int(beat_field[1]) - 1]
                previous = (
                    old_beats.get(beat_id, {}).get(beat_field[2])
                    if beat_id in prior.get("beat_ids", [])
                    else None
                )
            else:
                previous = prior.get(field)
            old_text = previous if isinstance(previous, str) else ""
            old_clauses = {typography_key(old_text[a:b]).strip() for a, b in _clauses(old_text)}
            edited = [
                (a, b)
                for a, b in _clauses(text)
                if typography_key(text[a:b]).strip() not in old_clauses
            ]
            warnings.append(
                BlueprintWarning(
                    kind="linked_check",
                    scene=f"Scene {scene['scene_number']} · {scene['title']}",
                    reason=(
                        "This direction changed. Check whether the linked details "
                        "still describe the intended scene."
                    ),
                    direction=LinkedDetail(
                        label=field.replace("_", " ").capitalize(), text=text, highlights=edited
                    ),
                    related=linked,
                )
            )
    return warnings
