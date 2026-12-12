"""Isolated, bounded first-offer experiment. The main app never imports this runner."""

import argparse
import asyncio
import hashlib
import json
import secrets
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import asdict
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal, Self
from uuid import UUID

from open_hollywood_api.persistence.database import create_session_factory, create_sqlite_engine
from open_hollywood_api.persistence.models import (
    Artifact,
    ArtifactStatus,
    ArtifactVersion,
    WorkflowRun,
)
from open_hollywood_api.services import blueprint_model_executor as plan
from open_hollywood_api.services.blueprint_workflow import BlueprintWorkflowService
from open_hollywood_engine.artifacts import ArtifactKind as Kind
from open_hollywood_engine.artifacts import CreativeBrief, MaturityMode, StoryBlueprint, StoryFormat
from open_hollywood_engine.evaluations import canonical_sha256 as digest
from open_hollywood_engine.models import (
    InvocationContext,
    MessageRole,
    ModelCallBudget,
    ModelDeployment,
    ModelGatewayError,
    ModelMessage,
    ModelRequest,
    ModelResponse,
    ModelSettings,
)
from open_hollywood_engine.workflows import (
    BLUEPRINT_NODE_DEFINITIONS,
    ArtifactReference,
    BlueprintNodeResult,
    BlueprintNodeTask,
    RetryableSpecialistError,
)
from open_hollywood_engine.workflows import (
    BlueprintNode as Node,
)
from open_hollywood_worker.runtime import INTERACTIVE_CONSTRAINTS
from pydantic import BaseModel, ConfigDict, ValidationError, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from scripts import terra_blueprint_reasoning as trial
from scripts.alternate_blueprint_pilot import REFINED_VERSION, Encounter, refined_encounter_planner
from scripts.terra_blueprint_reasoning import MODEL, REPO, SPEC, Prompt, check, read, save, sha

ROOT = REPO / "data/diagnostics/terra-two-pass-2026-12-12"
PUBLIC = REPO / "docs/handoffs" / ROOT.name
VERSION = "two-pass-1"
PROMPTS = (
    Prompt(
        "OH-TP-001",
        "Paid in Advance",
        "Write a Western suspense story set in 1887. A stranger pays the town undertaker "
        "in advance for a funeral. An hour later the man named on the receipt walks in "
        "to buy flowers for his wife's grave.",
        35104607,
    ),
    Prompt(
        "OH-TP-002",
        "Opening Night",
        "Write a gloriously silly farce about an amateur theatre company performing a murder "
        "mystery. On opening night the actor playing the corpse refuses to stay dead.",
        29184517,
    ),
    Prompt(
        "OH-TP-003",
        "The Leaving Present",
        "Write a dry social comedy about a retirement lunch at a small firm. Just before "
        "the speeches, the guest of honour announces that she has decided to stay.",
        71629063,
    ),
    Prompt(
        "OH-TP-004",
        "Two Beginners",
        "Write a quiet romantic comedy about two people who meet at a beginners' evening "
        "class in Italian. Both are already fluent.",
        81562039,
    ),
    Prompt(
        "OH-TP-005",
        "The Spare Room",
        "Write a contemporary comedy about a couple who rent out their spare room for a "
        "weekend. Their first paying guest is the man's mother.",
        14360087,
    ),
)
ARMS = ("original", "first", "second")
STAGES = (Node.BRIEF, Node.PREMISE, Node.CHARACTER_SPECIALIST, Node.WORLD_SPECIALIST)
SETTINGS = ModelSettings(thinking=False)
BUDGET = ModelCallBudget(24_000, 16_000, Decimal("0.11"))
CAP = Decimal("2.70")
PASS_ONE = """Which choice made the story too predictable or settled the outcome too soon?
Ask a specific question about why these people collide here. Propose two genuinely different
ways to arrange their motives, relationships, actions or setting. Choose the one that most
strongly delivers the requested genre. Make an action force a revealing response from someone
else. Reopen any invented ending, even if it slipped into the history or response."""
PASS_TWO = """Challenge the apparent resolution of this encounter. Ask a specific question
about the person closest to losing something important. What have they already risked, how
far would they still go, what would they accept losing, and what could credibly make them stop?
Compare two different final attempts or reasons to stop, each with a specific consequence
someone else must face. Choose one. Let the response force a new decision and make its price
visible. Draw the limit from the person's history, the setting and the genre. Keep a quiet
outcome if earned. Do not assume that greater severity improves the story."""
DEVELOP = """Develop a short fiction idea before integration. Preserve the producer's explicit
requirements and maturity. Treat every model invention as revisable. Protect the best earlier
moment. Give two concise alternatives, a choice and a short editorial justification. Supply
the complete revised direction. Put the chosen action, reply and possible cost in the encounter
itself so the next planner can use them. Leave the ultimate outcome open unless specified.
Update the brief, relationships, character arcs and world to agree. Use only valid IDs, keep
the cast count consistent and leave location and world character references empty. Initial
knowledge covers only the start of the story. Return only the requested JSON."""
SELECT = """Compare two anonymous story directions for the original prompt and genre.
Judge the specific actions, motives, consequences and strongest moment each would lose by
adopting the other. Prefer earned developments over novelty for its own sake. Choose X, Y or
tie. Identify any remaining consequential weakness and whether it warrants another attempt.
Do not infer generation order. Supply a short editorial judgment in the requested JSON."""


class Frozen(BaseModel):
    model_config = ConfigDict(
        extra="forbid", frozen=True, str_strip_whitespace=True, str_min_length=1
    )


class Direction(Frozen):
    brief: plan._BriefOutput
    encounter: Encounter
    cast: plan._CharacterOutput
    world: plan._WorldOutput

    def canonical(self) -> dict[str, Any]:
        result = self.model_dump(mode="json")
        for section in ("cast", "world"):
            for items in result[section].values():
                items.sort(key=lambda item: item["id"])
        return result

    @model_validator(mode="after")
    def coherent(self) -> Self:
        cast = self.cast.characters
        people = {c.id for c in cast}
        places = {p.id for p in self.world.locations}
        if len(people) != len(cast) or len(cast) != self.brief.target_significant_character_count:
            raise ValueError("Use unique characters and match the brief count")
        for items in (self.cast.relationships, self.world.locations, self.world.world_rules):
            if len({row.id for row in items}) != len(items):
                raise ValueError("Repeated identifier")
        for rel in self.cast.relationships:
            if not {rel.source_character_id, rel.target_character_id} <= people:
                raise ValueError("Unknown relationship participant")
        if any(place.associated_character_ids for place in self.world.locations):
            raise ValueError("Keep location character references empty")
        for rule in self.world.world_rules:
            if rule.relevant_character_ids or not set(rule.relevant_location_ids) <= places:
                raise ValueError("Invalid world references")
        return self

    def outputs(self, prompt: Prompt) -> dict[Node, list[tuple[Kind, BaseModel]]]:
        brief = CreativeBrief(
            original_premise=prompt.text,
            story_format=StoryFormat.SHORT_PROSE,
            genres=("fiction",),
            maturity=MaturityMode.STANDARD_FICTION,
            **self.brief.model_dump(),
        )
        return {
            Node.BRIEF: [(Kind.CREATIVE_BRIEF, brief)],
            Node.PREMISE: [(Kind.PREMISE, self.encounter)],
            Node.CHARACTER_SPECIALIST: [
                *((Kind.CHARACTER, c) for c in self.cast.characters),
                *((Kind.RELATIONSHIP, r) for r in self.cast.relationships),
            ],
            Node.WORLD_SPECIALIST: [
                *((Kind.LOCATION, location) for location in self.world.locations),
                *((Kind.WORLD_RULE, w) for w in self.world.world_rules),
            ],
        }


class Revision(Frozen):
    question: str
    alternative_a: str
    alternative_b: str
    choice: Literal["A", "B"]
    editorial_reason: str
    preserved_moment: str
    commitment_and_limit: str
    consequence: str
    direction: Direction

    @model_validator(mode="after")
    def distinct(self) -> Self:
        if self.alternative_a.casefold() == self.alternative_b.casefold():
            raise ValueError("Give two distinct alternatives")
        return self


class Judgment(Frozen):
    strongest_x: str
    strongest_y: str
    preference: Literal["X", "Y", "tie"]
    editorial_reason: str
    remaining_weakness: str
    another_attempt_warranted: bool


def now() -> str:
    return datetime.now(UTC).isoformat()


def record(path: Path, obj: dict[str, Any]) -> None:
    if path.exists():
        check(read(path) == obj, "Previously saved result differs")
    else:
        save(path, obj)


def total(folder: Path) -> dict[str, Any]:
    summary = Counter[str]()
    cost = Decimal(0)
    for path in folder.glob("*/call-*/reservation.json"):
        ticket = read(path)
        receipt = path.with_name("receipt.json")
        if receipt.exists():
            data = read(receipt)
            check(
                data["reservation"] == digest(ticket)
                and data["reasoning"] == 0
                and data["model"] == MODEL,
                "Receipt drift",
            )
        else:
            data = ticket
            summary["uncertain" if path.with_name("unknown.json").exists() else "pending"] += 1
        cost += Decimal(data["usd"])
        summary["calls"] += 1
        for field in ("input", "output"):
            summary[field] += data[field]
    return {**summary, "usd": str(cost)}


def allowance(prompt: Prompt) -> Decimal:
    return Decimal("0.70" if prompt == PROMPTS[0] else "0.50")


def original_role(task: Node) -> str:
    role = BLUEPRINT_NODE_DEFINITIONS[task].specialist_role
    if role is None:
        raise ValueError("Invalid role")
    return role


class Gateway(trial.TrialGateway):
    """Journal one strict, non-thinking request before awaiting either provider endpoint."""

    def __init__(self, folder: Path, prompt: Prompt, **kwargs: Any) -> None:
        super().__init__(folder, prompt, "none", **kwargs)
        self.last_call: dict[int, Path] = {}

    def reserve(self, request: ModelRequest) -> Path:
        role = request.invocation.specialist_role
        version = request.invocation.prompt_template_version
        data = json.loads(request.messages[-1].content)
        check(
            request.model_identifier == MODEL
            and request.provider == "openai"
            and request.deployment == ModelDeployment.CLOUD
            and request.budget == BUDGET
            and request.settings == ModelSettings(seed=self.prompt.seed, thinking=False)
            and data["frozen_user_premise"] == self.prompt.text
            and data["frozen_benchmark_constraints"] == INTERACTIVE_CONSTRAINTS
            and data["assignment"]["human_revision_instruction"] is None
            and data["assignment"]["specialist_role"] == role,
            "Unmatched input",
        )
        refs = request.invocation.input_artifact_version_ids
        if role in trial.ROLES:
            check(
                version == REFINED_VERSION and self.folder.name in (*ARMS, "independent"),
                "Wrong integration contract",
            )
            with closing(
                sqlite3.connect((self.folder / "project.sqlite").as_uri() + "?mode=ro", uri=True)
            ) as db:
                items = data["input_artifacts"]
                check({UUID(it["artifact_version_id"]) for it in items} == set(refs), "Input drift")
                for it in items:
                    row = db.execute(
                        "SELECT content FROM artifact_versions WHERE id=?",
                        (UUID(it["artifact_version_id"]).hex,),
                    ).fetchone()
                    check(row and json.loads(row[0]) == it["content"], "Artifact changed")
        else:
            check(
                role in ("conflict_planner", "resolution_planner", "direction_selector")
                and version == VERSION
                and self.folder.name.startswith("task-"),
                "Unknown specialist",
            )
        body, _ = self._body(request, SPEC)
        check(
            body["reasoning"] == {"effort": "none"}
            and body["store"] is False
            and not {"temperature", "top_p", "seed"}.intersection(body)
            and body["text"]["format"]["strict"]
            and body["service_tier"] == "default",
            "OpenAI settings changed",
        )
        case = self.folder.parent
        usage = total(case)
        limit = 22 if self.prompt == PROMPTS[0] else 18
        check(
            not self.paused
            and not (ROOT / "STOP").exists()
            and usage.get("calls", 0) < limit
            and Decimal(usage["usd"]) + BUDGET.max_cost_usd <= allowance(self.prompt),
            "Stopped or insufficient reservation",
        )
        previous = list(self.folder.glob("call-*/reservation.json"))
        check(sum(read(p)["role"] == role for p in previous) < 2, "Technical attempts exhausted")
        path = self.folder / f"call-{len(previous) + 1:02d}"
        path.mkdir()
        save(
            path / "reservation.json",
            dict(
                at=now(),
                role=role,
                version=version,
                effort="none",
                source_versions=list(map(str, refs)),
                request_sha256=hashlib.sha256(
                    json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
                input=BUDGET.max_input_tokens,
                output=BUDGET.max_output_tokens,
                usd=str(BUDGET.max_cost_usd),
            ),
        )
        self.last_call[id(request)] = path
        return path

    async def generate(self, request: ModelRequest) -> ModelResponse:
        try:
            response = await super().generate(request)
        except ModelGatewayError as error:
            path = self.last_call.get(id(request))
            if path and not (path / "receipt.json").exists():
                save(
                    path / "unknown.json",
                    dict(
                        at=now(),
                        actual="unknown",
                        debit_usd="0.11",
                        code=str(error.code),
                        reservation=sha(path / "reservation.json"),
                    ),
                )
                self.paused = False
                if "HTTP 503" in str(error) or "timed out" in str(error):
                    raise ModelGatewayError(
                        error.code, "Unreceipted attempt debited", retryable=True
                    ) from error
            raise
        finally:
            self.last_call.pop(id(request), None)
        check(response.usage.reasoning_tokens == 0, "Unexpected reasoning tokens")
        return response


def direction_from(items: list[dict[str, Any]]) -> Direction:
    def group(kind: Kind) -> list[dict[str, Any]]:
        return [x["content"] for x in items if x["artifact_kind"] == kind]

    (brief,) = group(Kind.CREATIVE_BRIEF)
    (encounter,) = group(Kind.PREMISE)
    return Direction.model_validate(
        {
            "brief": {k: brief[k] for k in plan._BriefOutput.model_fields},
            "encounter": encounter,
            "cast": {
                "characters": group(Kind.CHARACTER),
                "relationships": group(Kind.RELATIONSHIP),
            },
            "world": {"locations": group(Kind.LOCATION), "world_rules": group(Kind.WORLD_RULE)},
        }
    )


def version(direction: Direction) -> UUID:
    return UUID(hex=digest(direction.canonical())[:32])


async def develop(
    folder: Path, prompt: Prompt, role: str, sources: list[Direction]
) -> dict[str, Any]:
    """One budgeted proposal or anonymous selection, with at most one technical repair."""
    folder.mkdir(exist_ok=True)
    schema: type[Revision | Judgment] = Judgment if role == "direction_selector" else Revision
    instruction = (
        SELECT
        if schema is Judgment
        else DEVELOP + "\n" + (PASS_ONE if role == "conflict_planner" else PASS_TWO)
    )
    inputs = {label: d.canonical() for label, d in zip(("X", "Y"), sources, strict=False)}
    ids = tuple(dict.fromkeys(version(d) for d in sources))
    task = {
        "assignment": {"specialist_role": role, "human_revision_instruction": None},
        "frozen_user_premise": prompt.text,
        "frozen_benchmark_constraints": INTERACTIVE_CONSTRAINTS,
        "candidates": inputs,
    }
    packet = {
        "instruction": instruction,
        "task": task,
        "sources": list(map(str, ids)),
        "schema": schema.model_json_schema(),
    }
    record(folder / "request.json", packet)
    answer = folder / "result.json"
    if answer.exists():
        existing = read(answer)
        check(existing["request"] == digest(packet), "Different inputs on resume")
        return schema.model_validate(existing["output"]).model_dump(mode="json")
    async with Gateway(folder, prompt) as gateway:
        for attempt in range(2):
            payload = dict(task)
            if attempt:
                payload["retry_context"] = read(folder / "repair.json")
            req = ModelRequest(
                model_identifier=MODEL,
                provider="openai",
                deployment=ModelDeployment.CLOUD,
                messages=(
                    ModelMessage(MessageRole.SYSTEM, instruction),
                    ModelMessage(MessageRole.USER, json.dumps(payload, ensure_ascii=False)),
                ),
                budget=BUDGET,
                invocation=InvocationContext(role, VERSION, ids),
                settings=ModelSettings(seed=prompt.seed, thinking=False),
                response_schema=schema.model_json_schema(),
            )
            try:
                response = await gateway.generate(req)
                result = schema.model_validate_json(response.content)
                if isinstance(result, Revision):
                    result.direction.outputs(prompt)
            except ModelGatewayError as error:
                if attempt or not error.retryable:
                    raise
                save(folder / "repair.json", {"code": str(error.code)})
                continue
            except ValidationError as error:
                if attempt:
                    raise
                save(
                    folder / "repair.json",
                    {
                        "correct": error.errors(
                            include_input=False, include_url=False, include_context=False
                        )[:5]
                    },
                )
                continue
            out = result.model_dump(mode="json")
            save(
                answer,
                {
                    "request": digest(packet),
                    "output": out,
                    "output_sha256": digest(out),
                    "wire_sha256": response.metadata["request_sha256"],
                },
            )
            return out
    raise ValueError("No validated output")


def ordered(refs: list[ArtifactReference]) -> tuple[ArtifactReference, ...]:
    return tuple(
        sorted(refs, key=lambda ref: (ref.kind.value, ref.artifact_key, str(ref.version_id)))
    )


async def foundation(folder: Path, prompt: Prompt) -> Direction:
    """Run just the ordinary upstream roles and freeze the integration inputs once."""
    engine = create_sqlite_engine(folder / "project.sqlite")
    sessions = create_session_factory(engine)
    run = UUID(read(folder / "case.json")["run"])
    try:
        with refined_encounter_planner():
            async with Gateway(folder, prompt) as gateway:
                executor = plan.ProfileRoutedBlueprintNodeExecutor(
                    session_factory=sessions, gateway=gateway, settings_override=SETTINGS
                )
                refs: list[ArtifactReference] = []

                async def specialist(node: Node) -> tuple[ArtifactReference, ...]:
                    task = BlueprintNodeTask(
                        run,
                        node,
                        original_role(node),
                        ordered(
                            [
                                r
                                for r in refs
                                if r.kind in BLUEPRINT_NODE_DEFINITIONS[node].input_kinds
                            ]
                        ),
                    )
                    try:
                        return (await executor.execute(task)).artifacts
                    except RetryableSpecialistError:
                        return (await executor.execute(task)).artifacts

                refs.extend(await specialist(Node.BRIEF))
                refs.extend(await specialist(Node.PREMISE))
                cast, world = await asyncio.gather(
                    specialist(Node.CHARACTER_SPECIALIST), specialist(Node.WORLD_SPECIALIST)
                )
                refs.extend(cast)
                refs.extend(world)
        with sessions() as session:
            items = list(plan._load_artifact_inputs(session, ordered(refs)))
        direction = direction_from(items)
        record(
            folder / "source.json",
            dict(inputs=items, direction_sha256=digest(direction.model_dump(mode="json"))),
        )
        return direction
    finally:
        engine.dispose()


def import_direction(
    folder: Path, sessions: sessionmaker[Session], prompt: Prompt, direction: Direction
) -> dict[Node, BlueprintNodeResult]:
    """Create immutable imports with a pointer to the separate proposal journal."""
    run = UUID(read(folder / "case.json")["run"])
    output = {}
    with sessions.begin() as session:
        project = session.get_one(WorkflowRun, run).project_id
        for node, artifacts in direction.outputs(prompt).items():
            refs = []
            for kind, value in artifacts:
                key = plan._artifact_key(node, kind, value)
                content = value.model_dump(mode="json")
                existing = session.scalar(
                    select(ArtifactVersion)
                    .join(Artifact)
                    .where(Artifact.artifact_key == key, Artifact.project_id == project)
                )
                if existing is None:
                    artifact = Artifact(
                        project_id=project,
                        artifact_key=key,
                        artifact_type=kind.value,
                        title=plan._artifact_title(kind, value),
                        status=ArtifactStatus.DRAFT,
                    )
                    existing = ArtifactVersion(
                        artifact=artifact,
                        version_number=1,
                        schema_version="1",
                        content=content,
                        content_sha256=digest(content),
                        change_summary=f"Imported proposal {version(direction)}",
                    )
                    session.add(existing)
                    session.flush()
                check(existing.content == content, "Changed imported artifact")
                refs.append(plan._reference(existing))
            output[node] = BlueprintNodeResult(artifacts=tuple(refs))
    return output


class Integrate:
    def __init__(
        self,
        executor: plan.ProfileRoutedBlueprintNodeExecutor,
        imports: dict[Node, BlueprintNodeResult],
    ) -> None:
        self.executor = executor
        self.imports = imports

    async def execute(self, task: BlueprintNodeTask) -> BlueprintNodeResult:
        if task.node in self.imports:
            return self.imports[task.node]
        return await self.executor.execute(task)


def offer(folder: Path, prompt: Prompt) -> dict[str, Any]:
    with closing(
        sqlite3.connect((folder / "project.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as db:
        check(
            db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            and db.execute("SELECT lower(status) FROM workflow_runs").fetchall() == [("paused",)]
            and db.execute("SELECT count(*) FROM human_decisions").fetchone() == (0,),
            "Not at first approval",
        )
        rows = db.execute(
            "SELECT specialist_role,request_settings,prompt_text FROM agent_invocations "
            "WHERE lower(status)='succeeded'"
        ).fetchall()
        roles = (
            trial.ROLES
            if folder.name == "original"
            else {"blueprint_integrator", "blueprint_critic"}
        )
        check(Counter(r[0] for r in rows) == Counter(roles), "Unexpected role count")
        for role, raw, text in rows:
            metadata = json.loads(raw)["provider_metadata"]
            check(
                metadata["effective_settings"]["reasoning"] == {"effort": "none"}
                and metadata["reasoning_tokens"] == 0,
                "Reasoning changed",
            )
            if role == "blueprint_integrator":
                items = json.loads(text.split("\n\n", 1)[1])["input_artifacts"]
                check(
                    direction_from(items).canonical() == read(folder / "direction.json")["value"],
                    "Integration lost the proposed direction",
                )
        ((vid, content),) = db.execute(
            "SELECT v.id,v.content FROM artifact_versions v JOIN artifacts a "
            "ON a.id=v.artifact_id WHERE a.artifact_type='story_blueprint'"
        ).fetchall()
    b = StoryBlueprint.model_validate_json(content)
    check(
        b.creative_brief.original_premise == prompt.text
        and b.creative_brief.maturity.value == "standard_fiction",
        "Changed producer requirements",
    )
    return {"id": vid, "blueprint": json.loads(content)}


async def integrate(folder: Path, prompt: Prompt, direction: Direction) -> None:
    db = folder / "project.sqlite"
    case = read(folder / "case.json")
    if not (folder / "verified.json").exists():
        engine = create_sqlite_engine(db)
        sessions = create_session_factory(engine)
        try:
            with refined_encounter_planner():
                imports = (
                    {}
                    if folder.name == "original"
                    else import_direction(folder, sessions, prompt, direction)
                )
                async with Gateway(folder, prompt) as gateway:
                    executor = plan.ProfileRoutedBlueprintNodeExecutor(
                        session_factory=sessions, gateway=gateway, settings_override=SETTINGS
                    )
                    async with BlueprintWorkflowService(
                        db, sessions, Integrate(executor, imports)
                    ) as service:
                        ready = await service.execute(UUID(case["run"]))
                        check(
                            ready.awaiting_approval and ready.interrupt_id, "No approval checkpoint"
                        )
        finally:
            engine.dispose()
        save(
            folder / "verified.json",
            {"digest": digest(offer(folder, prompt)), "interrupt": str(ready.interrupt_id)},
        )
    check(
        digest(offer(folder, prompt)) == read(folder / "verified.json")["digest"], "Offer changed"
    )


def protocol() -> dict[str, Any]:
    return {
        "version": VERSION,
        "model": SPEC.model_dump(mode="json"),
        "reasoning": "none",
        "constraints": INTERACTIVE_CONSTRAINTS,
        "roles": sorted(trial.ROLES),
        "planner": REFINED_VERSION,
        "cap": str(CAP),
        "per_call": str(BUDGET.max_cost_usd),
        "prompts": [{**asdict(p), "cap": str(allowance(p))} for p in PROMPTS],
        "independent": PROMPTS[0].code,
        "max_technical_retries": 1,
        "sources": {
            path: sha(REPO / path)
            for path in (
                "scripts/terra_two_pass.py",
                "scripts/alternate_blueprint_pilot.py",
                "scripts/terra_blueprint_reasoning.py",
                "apps/api/open_hollywood_api/services/blueprint_model_executor.py",
                "engine/open_hollywood_engine/models/openai.py",
                "engine/open_hollywood_engine/workflows/blueprint_graph.py",
            )
        },
    }


def arms(prompt: Prompt) -> tuple[str, ...]:
    return (*ARMS, "independent") if prompt == PROMPTS[0] else ARMS


def prepare(root: Path) -> str:
    check(
        sum(map(allowance, PROMPTS)) == CAP
        and INTERACTIVE_CONSTRAINTS["intended_maturity"] == "standard_fiction",
        "Unexpected configuration",
    )
    root.mkdir(parents=True)
    rng = secrets.SystemRandom()
    private: dict[str, Any] = {"nonce": secrets.token_hex(32)}
    orders = [list(ARMS[i:] + ARMS[:i]) for i in range(3)]
    if rng.randrange(2):
        orders = [list(reversed(row)) for row in orders]
    orders.extend([list(reversed(row)) for row in rng.sample(orders, 2)])
    rng.shuffle(orders)
    for prompt, reading in zip(PROMPTS, orders, strict=True):
        case = root / prompt.code
        case.mkdir()
        for arm in arms(prompt):
            trial.stage(case / arm, prompt)
        private[prompt.code] = {
            "order": reading,
            "flips": [bool(rng.randrange(2)) for _ in range(3)],
            "staged": {arm: sha(case / arm / "case.json") for arm in arms(prompt)},
        }
    save(root / "private.json", private)
    save(root / "protocol.json", {**protocol(), "assignment_commitment": digest(private)})
    return sha(root / "protocol.json")


def verify(root: Path, pin: str, prompt: Prompt) -> dict[str, Any]:
    private = read(root / "private.json")
    check(
        sha(root / "protocol.json") == pin
        and read(root / "protocol.json")
        == {**protocol(), "assignment_commitment": digest(private)},
        "Frozen sources changed",
    )
    key: dict[str, Any] = private[prompt.code]
    check(sorted(key["order"]) == sorted(ARMS), "Order drift")
    for arm in arms(prompt):
        folder = root / prompt.code / arm
        check(
            sha(folder / "case.json") == key["staged"][arm]
            and read(folder / "case.json")["prompt"] == asdict(prompt),
            "Project drift",
        )
    return key


async def compare(
    case: Path,
    prompt: Prompt,
    name: str,
    left: str,
    right: str,
    versions: dict[str, Direction],
    flip: bool,
) -> dict[str, Any]:
    labels = [left, right]
    if flip:
        labels.reverse()
    judgment = await develop(
        case / f"task-{name}", prompt, "direction_selector", [versions[arm] for arm in labels]
    )
    choice = judgment["preference"]
    winner = left if choice == "tie" else labels[0 if choice == "X" else 1]
    return {
        "order": labels,
        "choice": choice,
        "retained": winner,
        "would_stop": winner == left
        or not judgment["another_attempt_warranted"]
        or version(versions[left]) == version(versions[right]),
    }


async def run_case(root: Path, pin: str, prompt: Prompt) -> None:
    key = verify(root, pin, prompt)
    case = root / prompt.code
    if not (case / "started.json").exists():
        for arm in arms(prompt):
            folder = case / arm
            check(
                sha(folder / "project.sqlite") == read(folder / "case.json")["initial_db_sha256"],
                "Nonempty or changed starting project",
            )
        save(case / "started.json", {"at": now(), "protocol": pin})
    check(
        read(case / "started.json")["protocol"] == pin and not total(case).get("pending"),
        "Unresolved previous call or changed protocol",
    )
    versions: dict[str, Direction] = {}
    for arm in arms(prompt):
        path = case / arm / "direction.json"
        parent = "first" if arm == "second" else "original"
        if arm == "original":
            direction = (
                Direction.model_validate(read(path)["value"])
                if path.exists()
                else await foundation(case / arm, prompt)
            )
            upstream = sha(case / arm / "source.json")
        else:
            role = "conflict_planner" if arm == "first" else "resolution_planner"
            task = case / f"task-{arm}"
            result = await develop(task, prompt, role, [versions[parent]])
            direction = Direction.model_validate(result["direction"])
            upstream = sha(task / "result.json")
        versions[arm] = direction
        record(
            path,
            {
                "value": direction.canonical(),
                "version": str(version(direction)),
                "source_sha256": upstream,
                "parent": None if arm == "original" else str(version(versions[parent])),
            },
        )
        if arm == "first":
            first = await compare(case, prompt, "early", "original", arm, versions, key["flips"][0])
            record(case / "early.json", first)
    second = await compare(
        case, prompt, "late", first["retained"], "second", versions, key["flips"][1]
    )
    record(case / "late.json", second)
    if "independent" in versions:
        redraw = await compare(
            case, prompt, "extra", "second", "independent", versions, key["flips"][2]
        )
        record(case / "extra.json", redraw)
    print(f"{prompt.code} directions and anonymous comparisons saved", flush=True)
    for arm in arms(prompt):
        await integrate(case / arm, prompt, versions[arm])
    usage = total(case)
    check(not usage.get("pending") and Decimal(usage["usd"]) <= allowance(prompt), "Accounting")
    record(
        case / "complete.json",
        {
            "usage": usage,
            "protocol": pin,
            "would_keep": first["retained"] if first["would_stop"] else second["retained"],
            "after_two": second["retained"],
            "offers": {arm: sha(case / arm / "verified.json") for arm in arms(prompt)},
        },
    )
    print(f"{prompt.code} paused at approval. {usage}", flush=True)


def release(root: Path, pin: str, number: int, public: Path) -> None:
    prompt = PROMPTS[number - 1]
    case = root / prompt.code
    key = verify(root, pin, prompt)
    summary = read(case / "complete.json")
    check(summary["protocol"] == pin and summary["usage"] == total(case), "Unverified batch")
    for earlier in PROMPTS[: number - 1]:
        check(
            read(root / earlier.code / "impression.json")["release_sha256"]
            == sha(root / earlier.code / "release.json"),
            "Earlier reading is pending",
        )
    copies = {}
    for label, arm in zip(("One", "Two", "Three"), key["order"], strict=True):
        folder = case / arm
        result = offer(folder, prompt)
        check(
            sha(folder / "verified.json") == summary["offers"][arm]
            and digest(result) == read(folder / "verified.json")["digest"],
            "Version mismatch",
        )
        copy = trial.render(prompt.title, label, result["blueprint"])
        copies[label] = "\n".join(line.rstrip() for line in copy.splitlines()) + "\n"
    dest = public / f"trio-{number}"
    dest.mkdir(parents=True)
    outputs = {}
    for label, copy in copies.items():
        path = dest / f"Blueprint-{label}.md"
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(copy)
        outputs[label] = sha(path)
    save(case / "release.json", outputs)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("prepare")
    for command in ("run", "release"):
        action = actions.add_parser(command)
        action.add_argument("--pin", required=True)
        action.add_argument("--case", type=int, choices=range(1, 6), required=True)
        if command == "run":
            action.add_argument("--approved-usd", required=True, choices=[str(CAP)])
    args = parser.parse_args()
    if args.action == "prepare":
        print(prepare(ROOT))
    elif args.action == "run":
        asyncio.run(run_case(ROOT, args.pin, PROMPTS[args.case - 1]))
    else:
        release(ROOT, args.pin, args.case, PUBLIC)


if __name__ == "__main__":
    main()
