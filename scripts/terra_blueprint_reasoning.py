"""Compare Terra effort levels on isolated first offers. No production or approval operation."""

import argparse
import asyncio
import hashlib
import json
import os
import secrets
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import asdict, dataclass, replace
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal
from unittest.mock import patch
from uuid import UUID, uuid4

from alembic import command
from alembic.config import Config
from open_hollywood_api.persistence.database import create_session_factory, create_sqlite_engine
from open_hollywood_api.persistence.models import WorkflowRun
from open_hollywood_api.services.blueprint_model_executor import ProfileRoutedBlueprintNodeExecutor
from open_hollywood_api.services.blueprint_workflow import BlueprintWorkflowService
from open_hollywood_api.services.model_profiles import BUILTIN_PROFILE_IDS, ModelProfileStore
from open_hollywood_api.services.workspace import WorkspaceStore
from open_hollywood_engine.artifacts import ArtifactKind, StoryBlueprint
from open_hollywood_engine.evaluations import canonical_sha256
from open_hollywood_engine.models import (
    ModelDeployment,
    ModelGatewayError,
    ModelProfileMode,
    ModelRequest,
    ModelResponse,
    ModelSelection,
    ModelSettings,
    OpenAIGateway,
)
from open_hollywood_engine.models.openai_catalog import builtin_model_specs
from open_hollywood_engine.workflows import STORY_BLUEPRINT_GRAPH_VERSION, RunBudget
from open_hollywood_worker.runtime import INTERACTIVE_CONSTRAINTS

from scripts.alternate_blueprint_pilot import REFINED_VERSION, refined_encounter_planner

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "data/diagnostics/terra-reasoning-2026-12-12"
MODEL = "gpt-6.1-terra"
SPEC = builtin_model_specs()[MODEL]
LIMIT = RunBudget(
    max_model_calls=8,
    max_cost_usd=Decimal("0.40"),
    max_input_tokens=100_000,
    max_output_tokens=64_000,
    per_call_input_tokens=24_000,
    per_call_output_tokens=16_000,
    per_call_cost_usd=Decimal("0.11"),
)
ROLES = {
    "brief_architect",
    "premise_architect",
    "character_architect",
    "world_builder",
    "blueprint_integrator",
    "blueprint_critic",
}
type Effort = Literal["none", "high"]


@dataclass(frozen=True)
class Prompt:
    code: str
    title: str
    text: str
    seed: int


PROMPTS = (
    Prompt(
        "OH-RS-001",
        "First Prize",
        "Write a gloriously silly contemporary comedy about a seaside town holding a "
        "celebrity lookalike contest. Halfway through the judging, the real celebrity "
        "turns up and asks to enter.",
        75031691,
    ),
    Prompt(
        "OH-RS-002",
        "The Wake-Up Call",
        "Write a suspense story set in a snowbound hotel in 1932. A guest asks the night "
        "porter to wake her at five. An hour later, a man comes downstairs from her room "
        "and cancels the call.",
        41587213,
    ),
)


def check(ok: object, message: str) -> None:
    if not ok:
        raise ValueError(message)


def save(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Expected a journal object")
    return value


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def controls(effort: Effort) -> ModelSettings:
    check(
        effort in ("none", "high") and SPEC.default_reasoning_effort == "none",
        "Unexpected effort or catalog default",
    )
    return ModelSettings(thinking="high" if effort == "high" else False)


def stage(folder: Path, prompt: Prompt) -> None:
    folder.mkdir()
    db = folder / "project.sqlite"
    with patch.dict(os.environ, {"OPEN_HOLLYWOOD_DB_PATH": str(db)}):
        command.upgrade(Config(str(REPO / "alembic.ini")), "head")
    engine = create_sqlite_engine(db)
    sessions = create_session_factory(engine)
    try:
        store = ModelProfileStore(sessions)
        profile = store.configure_profile(
            BUILTIN_PROFILE_IDS[ModelProfileMode.CLOUD],
            local_model=None,
            cloud_model=ModelSelection("openai", MODEL, ModelDeployment.CLOUD),
        )
        store.activate_profile(profile.id)
        project = WorkspaceStore(sessions).create_story_project(
            request_id=uuid4(), premise=prompt.text, title="Short Story"
        )
        with sessions.begin() as session:
            run = session.get_one(WorkflowRun, project.workflow_run_id)
            config = profile.configuration.to_data()
            run.input_state = dict(
                run.input_state,
                execution_kind="interactive",
                model_profile_id=str(profile.id),
                model_profile_configuration=config,
                model_profile_configuration_sha256=canonical_sha256(config),
                premise=prompt.text,
                run_seed=prompt.seed,
                benchmark_constraints=INTERACTIVE_CONSTRAINTS,
            )
            run.budget = LIMIT.to_data()
    finally:
        engine.dispose()
    with closing(sqlite3.connect(db)) as con:
        con.execute("PRAGMA journal_mode=DELETE")
        check(con.execute("PRAGMA integrity_check").fetchone() == ("ok",), "Invalid staging DB")
    save(
        folder / "case.json",
        {
            "run": str(project.workflow_run_id),
            "prompt": asdict(prompt),
            "initial_db_sha256": sha(db),
        },
    )


def ledger(folder: Path) -> dict[str, Any]:
    totals = Counter[str]()
    cost = Decimal(0)
    for path in folder.glob("call-*/reservation.json"):
        ticket = read(path)
        response = path.with_name("receipt.json")
        if response.exists():
            data = read(response)
            check(data["reservation"] == canonical_sha256(ticket), "Receipt mismatch")
        else:
            data = ticket
            totals["pending"] += 1
        totals["calls"] += 1
        for field in ("input", "output", "reasoning"):
            totals[field] += data.get(field, 0)
        cost += Decimal(data["usd"])
    return {**totals, "usd": str(cost)}


class TrialGateway(OpenAIGateway):
    """Use the production Responses adapter and verify the controlled difference per call."""

    def __init__(self, folder: Path, prompt: Prompt, effort: Effort, **kwargs: Any) -> None:
        super().__init__(model_specs={MODEL: SPEC}, timeout_seconds=900, **kwargs)
        self.folder = folder
        self.prompt = prompt
        self.effort = effort
        self.paused = False

    def reserve(self, request: ModelRequest) -> Path:
        role = request.invocation.specialist_role
        data = json.loads(request.messages[-1].content)
        check(
            not self.paused
            and request.provider == "openai"
            and request.deployment == ModelDeployment.CLOUD
            and request.model_identifier == MODEL
            and role in ROLES
            and request.invocation.prompt_template_version == REFINED_VERSION
            and request.settings == replace(controls(self.effort), seed=self.prompt.seed)
            and data["frozen_user_premise"] == self.prompt.text
            and data["frozen_benchmark_constraints"] == INTERACTIVE_CONSTRAINTS
            and data["assignment"]["specialist_role"] == role
            and data["assignment"]["human_revision_instruction"] is None,
            "Trial input drift",
        )
        refs = request.invocation.input_artifact_version_ids
        items = data["input_artifacts"]
        check({UUID(it["artifact_version_id"]) for it in items} == set(refs), "Source mismatch")
        with closing(
            sqlite3.connect((self.folder / "project.sqlite").as_uri() + "?mode=ro", uri=True)
        ) as db:
            for item in items:
                row = db.execute(
                    "SELECT content FROM artifact_versions WHERE id=?",
                    (UUID(item["artifact_version_id"]).hex,),
                ).fetchone()
                check(row and json.loads(row[0]) == item["content"], "Changed source")
        if role == "blueprint_integrator":
            check(
                any(
                    i["artifact_kind"] == "premise" and "open_choice" in i["content"] for i in items
                )
                and "resolution" in data["output_schema"]["properties"],
                "Wrong planner",
            )
        body, _ = self._body(request, SPEC)
        other: Effort = "none" if self.effort == "high" else "high"
        mirror, _ = self._body(
            replace(request, settings=replace(controls(other), seed=self.prompt.seed)), SPEC
        )
        check(
            body["reasoning"] == {"effort": self.effort}
            and mirror == {**body, "reasoning": {"effort": other}}
            and not {"temperature", "top_p", "seed"}.intersection(body)
            and body["text"]["format"]["strict"] is True
            and body["store"] is False
            and body["service_tier"] == "default",
            "Unmatched OpenAI bodies",
        )
        # Both parallel specialists reserve synchronously before either awaits the provider.
        budget = request.budget
        used = ledger(self.folder)
        check(
            budget.max_input_tokens == LIMIT.per_call_input_tokens
            and budget.max_output_tokens == LIMIT.per_call_output_tokens
            and budget.max_cost_usd == LIMIT.per_call_cost_usd
            and used.get("calls", 0) < LIMIT.max_model_calls
            and used.get("input", 0) + budget.max_input_tokens <= LIMIT.max_input_tokens
            and used.get("output", 0) + budget.max_output_tokens <= LIMIT.max_output_tokens
            and Decimal(used["usd"]) + budget.max_cost_usd <= LIMIT.max_cost_usd,
            "Trial allowance exhausted",
        )
        previous = [
            p for p in self.folder.glob("call-*/reservation.json") if read(p)["role"] == role
        ]
        check(len(previous) < 2, "Role already tried twice")
        path = self.folder / f"call-{used.get('calls', 0) + 1:02d}"
        path.mkdir()
        save(
            path / "reservation.json",
            {
                "role": role,
                "effort": self.effort,
                "source_versions": list(map(str, refs)),
                "request_sha256": hashlib.sha256(
                    json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
                "matched_body_sha256": canonical_sha256(
                    {k: v for k, v in body.items() if k != "reasoning"}
                ),
                "input": budget.max_input_tokens,
                "output": budget.max_output_tokens,
                "usd": str(budget.max_cost_usd),
            },
        )
        return path

    async def generate(self, request: ModelRequest) -> ModelResponse:
        path = self.reserve(request)
        response = None
        try:
            response = await super().generate(request)
            return response
        except ModelGatewayError as exc:
            response = exc.response
            raise
        finally:
            if response is None:
                self.paused = True
            else:
                ticket = read(path / "reservation.json")
                check(
                    response.metadata["request_sha256"] == ticket["request_sha256"],
                    "Unmatched request",
                )
                save(
                    path / "receipt.json",
                    {
                        "reservation": canonical_sha256(ticket),
                        "model": response.provider_model_identifier,
                        "status": response.metadata["response_status"],
                        "input": response.usage.input_tokens,
                        "output": response.usage.output_tokens,
                        "reasoning": response.usage.reasoning_tokens,
                        "reasoning_reported": response.metadata["reasoning_tokens_reported"],
                        "cached": response.usage.cached_input_tokens,
                        "usd": str(response.estimated_cost_usd),
                        "latency_ms": response.timing.total_ms,
                    },
                )


def inspect_offer(folder: Path, effort: Effort) -> dict[str, Any]:
    usage = ledger(folder)
    check(
        not usage.get("pending") and Decimal(usage["usd"]) <= LIMIT.max_cost_usd, "Open reservation"
    )
    receipts = {}
    for path in folder.glob("call-*/reservation.json"):
        ticket = read(path)
        check(ticket["effort"] == effort, "Mixed efforts in one project")
        receipt = read(path.with_name("receipt.json"))
        receipts[ticket["role"], ticket["request_sha256"]] = receipt
    with closing(
        sqlite3.connect((folder / "project.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as db:
        check(
            db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            and db.execute("SELECT lower(status) FROM workflow_runs").fetchall() == [("paused",)]
            and db.execute("SELECT count(*) FROM human_decisions").fetchone() == (0,),
            "Expected one first offer at approval",
        )
        rows = db.execute(
            "SELECT specialist_role, request_settings FROM agent_invocations "
            "WHERE lower(status)='succeeded'"
        ).fetchall()
        check(Counter(r[0] for r in rows) == Counter(ROLES), "Incomplete specialist set")
        reasoning: dict[str, int | None] = {}
        for role, raw in rows:
            settings = json.loads(raw)
            metadata = settings["provider_metadata"]
            cfg = metadata["effective_settings"]
            check(
                settings["thinking"] == controls(effort).thinking
                and settings["temperature"] is None
                and settings["top_p"] is None
                and cfg["reasoning"] == {"effort": effort}
                and not {"seed", "temperature", "top_p"}.intersection(cfg),
                "Settings drift",
            )
            receipt = receipts[role, metadata["request_sha256"]]
            check(
                receipt["status"] == "completed"
                and receipt["model"] == MODEL
                and receipt["reasoning"] == metadata["reasoning_tokens"]
                and receipt["reasoning_reported"] == metadata["reasoning_tokens_reported"],
                "Receipt does not match invocation",
            )
            reasoning[role] = receipt["reasoning"] if receipt["reasoning_reported"] else None
        check((effort == "high") == any(reasoning.values()), "Reasoning usage needs inspection")
        ((vid, content),) = db.execute(
            "SELECT v.id,v.content FROM artifact_versions v JOIN artifacts a ON a.id=v.artifact_id "
            "WHERE a.artifact_type='story_blueprint'"
        ).fetchall()
    blueprint = StoryBlueprint.model_validate_json(content)
    check(
        blueprint.creative_brief.original_premise == read(folder / "case.json")["prompt"]["text"],
        "Premise changed",
    )
    return {"id": vid, "blueprint": json.loads(content), "usage": usage, "reasoning": reasoning}


async def execute(gateway: TrialGateway) -> None:
    folder = gateway.folder
    case = read(folder / "case.json")
    db = folder / "project.sqlite"
    check(
        case["prompt"] == asdict(gateway.prompt)
        and sha(db) == case["initial_db_sha256"]
        and not (folder / "started.json").exists(),
        "Slot already started or changed",
    )
    save(folder / "started.json", {"effort": gateway.effort})
    engine = create_sqlite_engine(db)
    sessions = create_session_factory(engine)
    try:
        with refined_encounter_planner():
            executor = ProfileRoutedBlueprintNodeExecutor(
                session_factory=sessions,
                gateway=gateway,
                settings_override=controls(gateway.effort),
            )
            async with BlueprintWorkflowService(db, sessions, executor) as workflow:
                ready = await workflow.execute(UUID(case["run"]))
                check(ready.awaiting_approval and ready.interrupt_id, "Missing approval checkpoint")
                (ref,) = [a for a in ready.artifacts if a.kind == ArtifactKind.STORY_BLUEPRINT]
    finally:
        engine.dispose()
    result = inspect_offer(folder, gateway.effort)
    check(ref.version_id.hex == result["id"], "Wrong Blueprint")
    save(
        folder / "verified.json",
        {"offer_sha256": canonical_sha256(result), "interrupt_id": ready.interrupt_id},
    )


def protocol() -> dict[str, Any]:
    sources = (
        "scripts/terra_blueprint_reasoning.py",
        "scripts/alternate_blueprint_pilot.py",
        "apps/api/open_hollywood_api/services/blueprint_model_executor.py",
        "engine/open_hollywood_engine/workflows/blueprint_graph.py",
        "engine/open_hollywood_engine/models/openai.py",
        "engine/open_hollywood_engine/models/openai_catalog.py",
    )
    return {
        "name": "terra-blueprint-reasoning-v1",
        "prompts": [asdict(p) for p in PROMPTS],
        "planner": REFINED_VERSION,
        "graph": STORY_BLUEPRINT_GRAPH_VERSION,
        "constraints": INTERACTIVE_CONSTRAINTS,
        "model": SPEC.model_dump(mode="json"),
        "efforts": ["none", "high"],
        "omitted": ["temperature", "top_p", "seed"],
        "per_offer": LIMIT.to_data(),
        "total_usd": str(LIMIT.max_cost_usd * len(PROMPTS) * 2),
        "sources": {source: sha(REPO / source) for source in sources},
    }


def prepare(root: Path) -> str:
    root.mkdir(parents=True)
    key: dict[str, Any] = {"nonce": secrets.token_hex(32), "order": []}
    first = ["none", "high"]
    secrets.SystemRandom().shuffle(first)
    for pair, prompt in enumerate(PROMPTS):
        slots = []
        for index, effort in enumerate((first[pair], first[1 - pair])):
            name = f"slot-{pair * 2 + index + 1:02d}"
            stage(root / name, prompt)
            slots.append({"folder": name, "effort": effort, "case": sha(root / name / "case.json")})
        secrets.SystemRandom().shuffle(slots)
        key["order"].append(slots)
    save(root / "private.json", key)
    save(root / "protocol.json", {**protocol(), "order_commitment": canonical_sha256(key)})
    return sha(root / "protocol.json")


def verify(root: Path, pin: str) -> list[list[dict[str, Any]]]:
    key = read(root / "private.json")
    check(
        sha(root / "protocol.json") == pin
        and read(root / "protocol.json")
        == {**protocol(), "order_commitment": canonical_sha256(key)},
        "Protocol or order changed",
    )
    order: list[list[dict[str, Any]]] = key["order"]
    check(len(order) == len(PROMPTS), "Invalid pair count")
    for i, pair in enumerate(order):
        check(
            sorted(item["effort"] for item in pair) == ["high", "none"]
            and sorted(item["folder"] for item in pair)
            == [f"slot-{2 * i + 1:02d}", f"slot-{2 * i + 2:02d}"],
            "Invalid pair",
        )
        for item in pair:
            check(sha(root / item["folder"] / "case.json") == item["case"], "Case changed")
    return order


async def run(root: Path, pin: str) -> None:
    order = verify(root, pin)
    for prompt, pair in zip(PROMPTS, order, strict=True):
        first_requests = set()
        for item in sorted(pair, key=lambda x: x["folder"]):
            folder = root / item["folder"]
            if (folder / "verified.json").exists():
                verified(folder, item["effort"])
            else:
                async with TrialGateway(folder, prompt, item["effort"]) as gateway:
                    await execute(gateway)
            first_requests.add(read(folder / "call-01/reservation.json")["matched_body_sha256"])
        check(len(first_requests) == 1, "First requests differ beyond effort")
        print(f"{prompt.code} saved at approval.", flush=True)


def verified(folder: Path, effort: Effort) -> dict[str, Any]:
    result = inspect_offer(folder, effort)
    check(
        canonical_sha256(result) == read(folder / "verified.json")["offer_sha256"],
        "Saved offer changed",
    )
    return result


def render(title: str, label: str, b: dict[str, Any]) -> str:
    lines = [
        f"# {title} · Blueprint {label}",
        "## Original prompt",
        "> " + b["creative_brief"]["original_premise"],
    ]
    names = {
        row["id"]: str(row.get("name") or row.get("title") or row["id"])
        for field in ("characters", "locations", "beats")
        for row in b[field]
    }

    def heading(key: str) -> str:
        return key.replace("_", " ").capitalize()

    def fields(row: dict[str, Any], exclude: tuple[str, ...] = ()) -> None:
        for key, value in row.items():
            if key == "id" or key in exclude or value is None or value == []:
                continue
            if key.endswith(("_ids", "_id")):
                ids = value if isinstance(value, list) else [value]
                value = ", ".join(names.get(str(v), str(v)) for v in ids)
                key = key.removesuffix("_ids").removesuffix("_id")
            if isinstance(value, list):
                value = "\n" + "\n".join("- " + str(v) for v in value)
            lines.append(f"**{heading(key)}** · {value}")

    for key in (
        "logline",
        "central_conflict",
        "relationships",
        "scene_plans",
        "proposed_ending",
        "characters",
        "world_summary",
        "locations",
        "world_rules",
        "story_arc",
        "beats",
        "thematic_thesis",
        "voice_and_style_guide",
        "potential_risks",
        "unresolved_decisions",
        "creative_brief",
    ):
        value = b.get(key)
        if not value:
            continue
        lines.append("## " + heading(key))
        if isinstance(value, dict):
            fields(value, ("original_premise",))
        elif isinstance(value, list):
            for row in value:
                if isinstance(row, dict):
                    title_field = row.get("name") or row.get("title") or row.get("label")
                    if title_field:
                        lines.append("### " + title_field)
                    fields(row, ("name", "title", "label"))
                else:
                    lines.append("- " + str(row))
        else:
            lines.append(str(value))
    return "\n\n".join(lines) + "\n"


def release(root: Path, pin: str, number: int, destination: Path) -> None:
    order = verify(root, pin)
    prompt = PROMPTS[number - 1]
    copies = {}
    for label, item in zip(("One", "Two"), order[number - 1], strict=True):
        result = verified(root / item["folder"], item["effort"])
        copies[label] = render(prompt.title, label, result["blueprint"])
    destination.mkdir(parents=True)
    for label, copy in copies.items():
        with (destination / f"Blueprint-{label}.md").open(
            "x", encoding="utf-8", newline="\n"
        ) as stream:
            stream.write(copy)
    save(
        root / f"release-{number}.json",
        {label: sha(destination / f"Blueprint-{label}.md") for label in copies},
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("prepare")
    live = sub.add_parser("run")
    live.add_argument("--approved-protocol-sha256", required=True)
    live.add_argument("--approved-usd", required=True, choices=[protocol()["total_usd"]])
    issue = sub.add_parser("release")
    issue.add_argument("--pin", required=True)
    issue.add_argument("--pair", type=int, choices=(1, 2), required=True)
    args = parser.parse_args()
    if args.action == "prepare":
        print(prepare(ROOT))
    elif args.action == "run":
        asyncio.run(run(ROOT, args.approved_protocol_sha256))
    else:
        release(ROOT, args.pin, args.pair, REPO / "docs/handoffs" / ROOT.name / f"pair-{args.pair}")


if __name__ == "__main__":
    main()
