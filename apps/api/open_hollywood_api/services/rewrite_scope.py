"""Plan a manuscript pass against exact accepted scenes and their canonical history."""

from collections.abc import Sequence
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID, uuid5

from open_hollywood_engine.evaluations import canonical_sha256
from open_hollywood_engine.models import ModelCostBasis
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from open_hollywood_api.persistence.models import AgentInvocation, ArtifactVersion, WorkflowRun
from open_hollywood_api.services.creative_preferences import CreativePreference, scene_direction
from open_hollywood_api.services.draft_passages import DraftError


class ScopeOptions(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    impact: Literal["wording", "story", "full"] = "story"
    widen: tuple[str, ...] = Field(default=(), max_length=8)


class SceneScope(BaseModel):
    scene_id: str
    scene_number: int
    title: str
    action: Literal["carry", "check", "rewrite"]
    reason: str
    source_version_id: UUID | None


class ScopePreview(BaseModel):
    scenes: list[SceneScope]
    key: str
    options: ScopeOptions


def review_copy_id(run_id: UUID, source_id: UUID) -> UUID:
    return uuid5(run_id, f"continuity-review-copy:{source_id}")


class BranchScopeRequest(BaseModel):
    version_id: UUID
    options: ScopeOptions | None = None
    save: bool = False


class RewriteResult(BaseModel):
    plan: ScopePreview
    prose_unchanged: list[str]
    writer_scenes: list[str]
    model_calls: int
    input_tokens: int
    output_tokens: int
    cost_usd: str | None
    source_model_calls: int
    source_cost_usd: str | None


def estimated_production_cost(calls: Sequence[AgentInvocation]) -> str | None:
    """Include recorded estimates, but never treat an unpriced cloud call as free."""
    if any(c.cost_basis is ModelCostBasis.UNKNOWN and not c.estimated_cost_usd for c in calls):
        return None
    return str(sum((c.estimated_cost_usd for c in calls), start=Decimal("0")))


def _last_production(session: Session, source: WorkflowRun) -> WorkflowRun:
    # A human edit can retain previously accepted scenes but does not approve new bible history.
    while source.input_state.get("producer_edit") and source.parent_workflow_run_id:
        source = session.get_one(WorkflowRun, source.parent_workflow_run_id)
    return source


def _accepted_events(source: WorkflowRun) -> dict[str, list[UUID]]:
    results = {}
    for event in source.events:
        if event.event_type == "workflow.node.completed" and event.payload.get("node") == "accept":
            refs = event.payload.get("output_artifacts", [])
            if [r.get("artifact_kind") for r in refs] == [
                "scene_draft",
                "critique",
                "continuity_report",
                "story_bible_update",
                "story_bible",
            ]:
                results[refs[0]["artifact_version_id"]] = [
                    UUID(r["artifact_version_id"]) for r in refs[1:]
                ]
    return results


def _history(
    session: Session,
    source: WorkflowRun,
    refs: list[UUID],
    blueprint: UUID,
    prefix: list[str],
    scene_id: str,
    plan: dict[str, Any],
) -> list[str] | None:
    versions = [session.get(ArtifactVersion, id_) for id_ in refs]
    if any(v is None or v.artifact.project_id != source.project_id for v in versions):
        return None
    critique, report, delta, bible = [v.content for v in versions if v is not None]
    before_id = delta.get("source_story_bible_version_id")
    before = session.get(ArtifactVersion, UUID(before_id)) if before_id else None
    plan_id = report.get("scene_plan_version_id")
    scene_plan = session.get(ArtifactVersion, UUID(plan_id)) if plan_id else None

    def matches(version: dict[str, Any], expected: list[str]) -> bool:
        return (
            version.get("source_blueprint_version_id") == str(blueprint)
            and [s["artifact_version_id"] for s in version.get("accepted_scenes", [])] == expected
        )

    if (
        before is None
        or before.artifact.project_id != source.project_id
        or not matches(before.content, prefix[:-1])
        or not matches(bible, prefix)
        or report.get("story_bible_version_id") != before_id
        or report.get("scene_id") != scene_id
        or scene_plan is None
        or scene_plan.artifact.project_id != source.project_id
        or scene_plan.content != plan
        or report.get("scene_version_id") != prefix[-1]
        or critique.get("target_artifact_version_id") != prefix[-1]
        or delta.get("continuity_report_version_id") != str(refs[1])
        or delta.get("accepted_scene", {}).get("artifact_version_id") != prefix[-1]
    ):
        return None
    return [str(before.id), *map(str, refs)]


def plan_scope(
    session: Session,
    source: WorkflowRun,
    blueprint: ArtifactVersion,
    frozen: dict[str, Any],
    options: ScopeOptions,
    *,
    branch: bool,
) -> tuple[ScopePreview, dict[str, list[str]]]:
    plan = blueprint.content
    scenes = plan["scene_plans"]
    ids = {s["id"] for s in scenes}
    if set(options.widen) - ids:
        raise DraftError(
            "A selected scene is no longer in this blueprint. Preview the scope again."
        )
    originals = frozen["source_scenes"]
    notes = frozen.get("direction", {}).get("notes", [])
    produced = _last_production(session, source)
    applied = produced.input_state.get("producer_rewrite") or produced.input_state.get(
        "draft_branch", {}
    )
    prior = {p["id"]: p["version"] for p in applied.get("preferences", [])}
    reapply = frozen.get("direction", {}).get("preferences_only", False)
    preferences = [
        CreativePreference.model_validate(p)
        for p in frozen.get("preferences", [])
        if reapply or prior.get(p["id"]) != p["version"]
    ]
    reasons = {
        s["id"]: "You selected this scene for rewriting."
        for s in scenes
        if s["id"] in options.widen
    }
    global_reason = "You selected a full redraft." if options.impact == "full" else ""
    if any(n.get("scene_number") is None for n in notes):
        global_reason = global_reason or "A rewrite note applies to the whole story."
    for s in scenes:
        sid = s["id"]
        if any(n.get("scene_number") == s["scene_number"] for n in notes):
            reasons[sid] = "Your rewrite note targets this scene."
        if any(scene_direction(p, sid) for p in preferences):
            reasons.setdefault(
                sid,
                "You asked to apply the saved preferences again in this scene."
                if reapply
                else "A new or changed creative preference applies here.",
            )
        if any(
            f["scene_number"] == s["scene_number"] for f in frozen.get("continuity_changes", [])
        ):
            reasons.setdefault(sid, "A producer edit changed a story fact in this scene.")
    if branch:
        old = session.get_one(ArtifactVersion, UUID(frozen["source_blueprint_version_id"])).content
        if {k: v for k, v in old.items() if k not in {"beats", "scene_plans"}} != {
            k: v for k, v in plan.items() if k not in {"beats", "scene_plans"}
        } or [s["id"] for s in old["scene_plans"]] != [s["id"] for s in scenes]:
            global_reason = (
                global_reason or "The governing blueprint or scene order changed across the story."
            )
        beats = {b["id"]: b for b in old["beats"]}
        new_beats = {b["id"]: b for b in plan["beats"]}
        linked = {bid for s in scenes for bid in s["beat_ids"]}
        if any(
            beats.get(bid) != new_beats.get(bid)
            for bid in (beats.keys() | new_beats.keys()) - linked
        ):
            global_reason = global_reason or "A changed beat has no current scene assignment."
        old_scenes = {s["id"]: s for s in old["scene_plans"]}
        for s in scenes:
            if old_scenes.get(s["id"]) != s or any(
                beats.get(k) != new_beats.get(k) for k in s["beat_ids"]
            ):
                reasons[s["id"]] = "This scene plan or a linked beat changed."
        if not reasons and not global_reason:
            global_reason = "No individual scene was targeted on this new direction."
    check_dependencies = options.impact == "story" or bool(frozen.get("continuity_changes"))
    events = (
        _accepted_events(produced)
        if options.impact == "wording" and not global_reason and not check_dependencies
        else {}
    )
    history: dict[str, list[str]] = {}
    rows: list[SceneScope] = []
    prefix = []
    for s in scenes:
        sid = s["id"]
        ref = originals.get(sid)
        prefix.append(ref)
        action: Literal["carry", "check", "rewrite"]
        if reason := (
            global_reason or reasons.get(sid) or ("This is a new scene." if not ref else "")
        ):
            action = "rewrite"
        else:
            action = "check"
            reason = (
                "Check setup, character knowledge, motivation and payoff against the story change."
                if check_dependencies
                else "Check the saved prose against the new continuity history."
            )
            if (
                len(history) == len(rows)
                and ref in events
                and (chain := _history(session, source, events[ref], blueprint.id, prefix, sid, s))
            ) and (not rows or history[rows[-1].scene_id][-1] == chain[0]):
                history[sid] = chain
                action = "carry"
                reason = "The earlier prose, plan and accepted story-bible history still match."
        rows.append(
            SceneScope(
                scene_id=sid,
                scene_number=s["scene_number"],
                title=s["title"],
                action=action,
                reason=reason,
                source_version_id=ref,
            )
        )
    key = canonical_sha256(
        {
            "schema": 1,
            "source": str(source.id),
            "blueprint": str(blueprint.id),
            "options": options.model_dump(mode="json"),
            "direction": {
                k: v for k, v in frozen.get("direction", {}).items() if k != "preview_key"
            },
            "preferences": frozen.get("preferences", []),
            "rows": [r.model_dump(mode="json") for r in rows],
        }
    )
    return ScopePreview(scenes=rows, key=key, options=options), history
