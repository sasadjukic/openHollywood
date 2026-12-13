"""Isolated first-offer comparison. Prepare and release are local. Only run can spend."""

import argparse
import asyncio
import hashlib
import json
import os
import secrets
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from typing import Any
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
from open_hollywood_engine.artifacts import StoryBlueprint
from open_hollywood_engine.evaluations import canonical_sha256 as digest
from open_hollywood_engine.models import (
    ModelDeployment,
    ModelGatewayError,
    ModelGatewayErrorCode,
    ModelProfileMode,
    ModelRequest,
    ModelResponse,
    ModelSelection,
    ModelSettings,
    OpenAIGateway,
)
from open_hollywood_engine.models.openai_catalog import OpenAIModelSpec
from open_hollywood_engine.workflows import STORY_BLUEPRINT_GRAPH_VERSION, RunBudget
from open_hollywood_worker.runtime import INTERACTIVE_CONSTRAINTS

from scripts import terra_blueprint_reasoning as trial
from scripts.alternate_blueprint_pilot import REFINED_VERSION, refined_encounter_planner
from scripts.terra_blueprint_reasoning import REPO, ROLES, Prompt, check, read, save, sha
from scripts.terra_two_pass import PROMPTS as PREVIOUS
from scripts.terra_two_pass import now, record

ROOT = REPO / "data/diagnostics/astra-blueprints-2026-12-13"
PUBLIC = REPO / "docs/handoffs" / ROOT.name
PROMPTS = (PREVIOUS[4], PREVIOUS[1], PREVIOUS[0])
ASTRA = "gpt-6.3-astra"
TERRA = trial.MODEL
SPECS = {
    ASTRA: OpenAIModelSpec(
        model_identifier=ASTRA,
        context_window=1_050_000,
        max_input_tokens=272_000,
        max_output_tokens=128_000,
        supports_structured_output=True,
        reasoning_efforts=("low", "medium", "high", "xhigh", "max"),
        default_reasoning_effort="low",
        input_usd_per_million="8.00",
        cached_input_usd_per_million="0.40",
        input_charge_multiplier="1.25",
        output_usd_per_million="40.00",
        pricing_version="openai-standard-2026-12-13",
    ),
    TERRA: trial.SPEC,
}
EFFORT = "low"
CAPS = {2: Decimal("3.96"), 3: Decimal("5.00")}
ORIGINAL_PIN = "791a42b8fe8c3f78094d68d93a557812eb058e0e043cb1b04ed67694a759e189"
REVIEWED_TICKET = "a827dc7f1596b2a1a015463c5dda8ec85df40c773bb130ba2fe8642140095aee"
REVIEWED_PATH = Path("slot-12a44fd7fe75/call-03/reservation.json")
LIMITS = {
    model: RunBudget(
        max_model_calls=8,
        max_input_tokens=100_000,
        max_output_tokens=64_000,
        per_call_input_tokens=24_000,
        per_call_output_tokens=16_000,
        per_call_cost_usd=Decimal("0.11") * ratio,
        max_cost_usd=Decimal("0.22") * ratio,
    )
    for model, ratio in ((ASTRA, 8), (TERRA, 1))
}


def stage(folder: Path, prompt: Prompt, model: str) -> None:
    """Opt into the pilot catalog only while configuring this disposable project."""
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
            cloud_model=ModelSelection("openai", model, ModelDeployment.CLOUD),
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
                model_profile_configuration_sha256=digest(config),
                premise=prompt.text,
                run_seed=prompt.seed,
                benchmark_constraints=INTERACTIVE_CONSTRAINTS,
            )
            run.budget = LIMITS[model].to_data()
    finally:
        engine.dispose()
    with closing(sqlite3.connect(db)) as con:
        con.execute("PRAGMA journal_mode=DELETE")
        check(con.execute("PRAGMA integrity_check").fetchone() == ("ok",), "Invalid project")
    save(
        folder / "case.json",
        dict(
            run=str(project.workflow_run_id),
            prompt=asdict(prompt),
            model=model,
            initial_db_sha256=sha(db),
        ),
    )


def protocol() -> dict[str, Any]:
    sources = [
        *trial.protocol()["sources"],
        "scripts/terra_two_pass.py",
        "scripts/astra_blueprint_comparison.py",
        "apps/api/open_hollywood_api/services/model_profiles.py",
        "apps/worker/open_hollywood_worker/runtime.py",
    ]
    return dict(
        version="astra-first-offer-1",
        prompts=[asdict(p) for p in PROMPTS],
        planner=REFINED_VERSION,
        graph=STORY_BLUEPRINT_GRAPH_VERSION,
        roles=sorted(ROLES),
        constraints=INTERACTIVE_CONSTRAINTS,
        effort=EFFORT,
        specs={k: v.model_dump(mode="json") for k, v in SPECS.items()},
        limits={k: v.to_data() for k, v in LIMITS.items()},
        caps={str(k): str(v) for k, v in CAPS.items()},
        sources={s: sha(REPO / s) for s in sources},
    )


def prepare(root: Path) -> str:
    check(INTERACTIVE_CONSTRAINTS["intended_maturity"] == "standard_fiction", "Maturity drift")
    root.mkdir(parents=True)
    catalog = root / "catalog.json"
    save(catalog, [v.model_dump(mode="json") for v in SPECS.values()])
    rng = secrets.SystemRandom()
    opening = list(SPECS)
    rng.shuffle(opening)
    private: dict[str, Any] = {"nonce": secrets.token_hex(32), "order": []}
    with patch.dict(os.environ, {"OPEN_HOLLYWOOD_OPENAI_MODELS_PATH": str(catalog)}):
        for i, prompt in enumerate(PROMPTS):
            pair = []
            order = (
                opening if i == 0 else list(reversed(opening)) if i == 1 else rng.sample(opening, 2)
            )
            for model in order:
                folder = root / ("slot-" + secrets.token_hex(6))
                stage(folder, prompt, model)
                pair.append(dict(folder=folder.name, model=model, case=sha(folder / "case.json")))
            private["order"].append(pair)
    save(root / "private.json", private)
    save(
        root / "protocol.json",
        {**protocol(), "assignment": digest(private), "catalog": sha(catalog)},
    )
    return sha(root / "protocol.json")


def verify(root: Path, pin: str) -> list[list[dict[str, str]]]:
    key = read(root / "private.json")
    frozen = root / "protocol.json"
    expected = protocol()
    if sha(frozen) == ORIGINAL_PIN:
        # Keep the initial commitment. The amendment changes only runner scheduling
        # and the accounting of one identified interruption.
        runner = "scripts/astra_blueprint_comparison.py"
        check(
            sha(root / "recovery.json") == pin
            and read(root / "recovery.json")
            == {
                "original": ORIGINAL_PIN,
                "current_runner": expected["sources"][runner],
                "dispatch": "serial",
                "reservation": REVIEWED_TICKET,
                "unknown_usd": "0.88",
                "affected_limit": "2.64",
                "cap": "5.00",
            }
            and sha(root / REVIEWED_PATH) == REVIEWED_TICKET,
            "Recovery approval mismatch",
        )
        expected["sources"][runner] = sha(root / "runner-before-serialization.txt")
    else:
        check(sha(frozen) == pin, "Protocol fingerprint mismatch")
    check(
        read(frozen)
        == {**expected, "assignment": digest(key), "catalog": sha(root / "catalog.json")},
        "Protocol, sources or blind assignments changed",
    )
    pairs: list[list[dict[str, str]]] = key["order"]
    for prompt, pair in zip(PROMPTS, pairs, strict=True):
        check(sorted(x["model"] for x in pair) == sorted(SPECS), "Bad pairing")
        for slot in pair:
            path = root / slot["folder"] / "case.json"
            data = read(path)
            check(
                sha(path) == slot["case"]
                and data["model"] == slot["model"]
                and data["prompt"] == asdict(prompt),
                "Staged case changed",
            )
    return pairs


def total(root: Path) -> Decimal:
    return sum((Decimal(trial.ledger(p)["usd"]) for p in root.glob("slot-*")), Decimal(0))


def usage_and_limit(folder: Path, model: str) -> tuple[dict[str, Any], Decimal]:
    # trial.ledger counts every pending reservation at its maximum, even after review.
    usage = trial.ledger(folder)
    limit = LIMITS[model].max_cost_usd
    ticket = folder.parent / REVIEWED_PATH
    if (
        folder == ticket.parents[1]
        and ticket.exists()
        and not ticket.with_name("receipt.json").exists()
    ):
        check(
            sha(ticket) == REVIEWED_TICKET
            and model == ASTRA
            and read(folder.parent / "recovery.json")["reservation"] == REVIEWED_TICKET,
            "Unreviewed reservation",
        )
        usage["pending"] -= 1
        usage["unknown_usd"] = "0.88"
        limit += Decimal("0.88")
    return usage, limit


class Gateway(OpenAIGateway):
    def __init__(
        self, folder: Path, prompt: Prompt, model: str, cap: Decimal, **kwargs: Any
    ) -> None:
        super().__init__(model_specs=SPECS, timeout_seconds=900, **kwargs)
        self.folder, self.prompt, self.model, self.cap = folder, prompt, model, cap
        self.paused = False
        self.dispatch = asyncio.Lock()

    def reserve(self, request: ModelRequest) -> Path:
        root = self.folder.parent
        role = request.invocation.specialist_role
        refs = request.invocation.input_artifact_version_ids
        payload = json.loads(request.messages[-1].content)
        check(
            request.model_identifier == self.model
            and request.provider == "openai"
            and request.deployment == ModelDeployment.CLOUD
            and role in ROLES
            and request.invocation.prompt_template_version == REFINED_VERSION
            and request.settings == ModelSettings(seed=self.prompt.seed, thinking="low")
            and payload["frozen_user_premise"] == self.prompt.text
            and payload["frozen_benchmark_constraints"] == INTERACTIVE_CONSTRAINTS
            and payload["assignment"]["specialist_role"] == role
            and payload["assignment"]["human_revision_instruction"] is None,
            "Input drift",
        )
        items = payload["input_artifacts"]
        check({UUID(i["artifact_version_id"]) for i in items} == set(refs), "Source mismatch")
        with closing(
            sqlite3.connect((self.folder / "project.sqlite").as_uri() + "?mode=ro", uri=True)
        ) as db:
            for item in items:
                row = db.execute(
                    "SELECT content FROM artifact_versions WHERE id=?",
                    (UUID(item["artifact_version_id"]).hex,),
                ).fetchone()
                check(row and json.loads(row[0]) == item["content"], "Changed source")
        body, _ = self._body(request, SPECS[self.model])
        check(
            body["reasoning"] == {"effort": EFFORT}
            and not {"temperature", "top_p", "seed", "tools"}.intersection(body)
            and body["text"]["format"]["strict"]
            and body["service_tier"] == "default"
            and body["store"] is False
            and body["background"] is False,
            "Wrong wire settings",
        )
        # A sibling waits for the previous receipt before making another reservation.
        budget = request.budget
        limit = LIMITS[self.model]
        used, allowance = usage_and_limit(self.folder, self.model)
        check(
            not self.paused
            and not (root / "STOP").exists()
            and budget.max_input_tokens == limit.per_call_input_tokens
            and budget.max_output_tokens == limit.per_call_output_tokens
            and budget.max_cost_usd == limit.per_call_cost_usd
            and used.get("calls", 0) < limit.max_model_calls
            and used.get("input", 0) + budget.max_input_tokens <= limit.max_input_tokens
            and used.get("output", 0) + budget.max_output_tokens <= limit.max_output_tokens
            and Decimal(used["usd"]) + budget.max_cost_usd <= allowance
            and total(root) + budget.max_cost_usd <= self.cap,
            "Stopped or budget exhausted",
        )
        prev = list(self.folder.glob("call-*/reservation.json"))
        check(sum(read(f)["role"] == role for f in prev) < 2, "Technical attempts exhausted")
        path = self.folder / f"call-{len(prev) + 1:02d}"
        path.mkdir()
        save(
            path / "reservation.json",
            dict(
                at=now(),
                role=role,
                model=self.model,
                effort=EFFORT,
                source_versions=list(map(str, refs)),
                input=budget.max_input_tokens,
                output=budget.max_output_tokens,
                usd=str(budget.max_cost_usd),
                request_sha256=hashlib.sha256(
                    json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
                matched_body_sha256=digest({k: v for k, v in body.items() if k != "model"}),
            ),
        )
        return path

    async def generate(self, request: ModelRequest) -> ModelResponse:
        async with self.dispatch:
            return await self.send_one(request)

    async def send_one(self, request: ModelRequest) -> ModelResponse:
        try:
            path = self.reserve(request)
        except ValueError as error:
            self.paused = True
            raise ModelGatewayError(
                ModelGatewayErrorCode.BUDGET_EXCEEDED,
                "Local reservation or input check failed",
                retryable=False,
            ) from error
        response = None
        try:
            response = await super().generate(request)
            return response
        except ModelGatewayError as error:
            response = error.response
            raise
        finally:
            if response is None:
                self.paused = True
            else:
                ticket = read(path / "reservation.json")
                check(
                    response.metadata["request_sha256"] == ticket["request_sha256"],
                    "Request mismatch",
                )
                u = response.usage
                save(
                    path / "receipt.json",
                    dict(
                        reservation=digest(ticket),
                        model=response.provider_model_identifier,
                        status=response.metadata["response_status"],
                        input=u.input_tokens,
                        output=u.output_tokens,
                        cached=u.cached_input_tokens,
                        reasoning=u.reasoning_tokens,
                        reasoning_reported=response.metadata["reasoning_tokens_reported"],
                        usd=str(response.estimated_cost_usd),
                        latency_ms=response.timing.total_ms,
                    ),
                )


def inspect(folder: Path, model: str) -> dict[str, Any]:
    usage, allowance = usage_and_limit(folder, model)
    check(
        not usage.get("pending") and Decimal(usage["usd"]) <= allowance,
        "Unresolved charge or over budget",
    )
    receipts = {}
    for path in folder.glob("call-*/reservation.json"):
        ticket = read(path)
        if not path.with_name("receipt.json").exists():
            check(usage.get("unknown_usd") and sha(path) == REVIEWED_TICKET, "Missing receipt")
            continue
        receipt = read(path.with_name("receipt.json"))
        check(
            ticket["model"] == receipt["model"] == model and ticket["effort"] == EFFORT,
            "Mixed models",
        )
        receipts[ticket["role"], ticket["request_sha256"]] = receipt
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
            "SELECT specialist_role, request_settings FROM agent_invocations "
            "WHERE lower(status)='succeeded'"
        ).fetchall()
        check(Counter(row[0] for row in rows) == Counter(ROLES), "Incomplete specialist set")
        for role, raw in rows:
            settings = json.loads(raw)
            meta = settings["provider_metadata"]
            receipt = receipts[role, meta["request_sha256"]]
            check(
                settings["thinking"] == EFFORT
                and meta["effective_settings"]["reasoning"] == {"effort": EFFORT}
                and meta["pricing"] == SPECS[model].model_dump(mode="json")
                and receipt["status"] == "completed"
                and receipt["reasoning"] == meta["reasoning_tokens"]
                and receipt["reasoning_reported"] == meta["reasoning_tokens_reported"],
                "Unmatched receipt",
            )
        ((vid, content),) = db.execute(
            "SELECT v.id,v.content FROM artifact_versions v JOIN artifacts a "
            "ON a.id=v.artifact_id WHERE a.artifact_type='story_blueprint'"
        ).fetchall()
    b = StoryBlueprint.model_validate_json(content)
    check(
        b.creative_brief.original_premise == read(folder / "case.json")["prompt"]["text"]
        and b.creative_brief.maturity.value == "standard_fiction",
        "Premise or maturity changed",
    )
    return {"id": vid, "blueprint": json.loads(content), "usage": usage}


def verified(folder: Path, model: str) -> dict[str, Any]:
    offer = inspect(folder, model)
    check(read(folder / "verified.json")["digest"] == digest(offer), "Saved Blueprint changed")
    return offer


async def execute(gateway: Gateway) -> None:
    folder = gateway.folder
    db = folder / "project.sqlite"
    case = read(folder / "case.json")
    if not (folder / "started.json").exists():
        check(sha(db) == case["initial_db_sha256"], "Initial database changed")
        save(folder / "started.json", dict(at=now(), model=gateway.model))
    engine = create_sqlite_engine(db)
    sessions = create_session_factory(engine)
    try:
        with refined_encounter_planner():
            executor = ProfileRoutedBlueprintNodeExecutor(
                session_factory=sessions,
                gateway=gateway,
                settings_override=ModelSettings(thinking="low"),
            )
            async with BlueprintWorkflowService(db, sessions, executor) as workflow:
                ready = await workflow.execute(UUID(case["run"]))
                check(ready.awaiting_approval and ready.interrupt_id, "Missing approval checkpoint")
    finally:
        engine.dispose()
    save(
        folder / "verified.json",
        dict(digest=digest(inspect(folder, gateway.model)), interrupt=str(ready.interrupt_id)),
    )


async def run(root: Path, pin: str, pairs: int, approved: Decimal) -> None:
    check(pairs in CAPS and approved == CAPS[pairs], "Wrong approval scope")
    with closing(sqlite3.connect(root / "coordinator.sqlite", timeout=0)) as lock:
        lock.execute("BEGIN IMMEDIATE")
        order = verify(root, pin)
        record(
            root / "scope.json",
            dict(pairs=pairs, cap=str(CAPS[pairs]), pin=sha(root / "protocol.json")),
        )
        check(
            not (root / "STOP").exists()
            and not any(
                usage_and_limit(f, read(f / "case.json")["model"])[0].get("pending")
                for f in root.glob("slot-*")
            ),
            "Stopped or missing receipt. Review before resuming",
        )
        access_checked = False
        for prompt, pair in zip(PROMPTS[:pairs], order[:pairs], strict=True):
            hashes = set()
            for slot in sorted(pair, key=lambda s: s["folder"]):
                folder = root / slot["folder"]
                model = slot["model"]
                if not (folder / "verified.json").exists():
                    async with Gateway(folder, prompt, model, approved) as gateway:
                        if not access_checked:
                            available = {m.model_identifier for m in await gateway.list_models()}
                            check(
                                set(SPECS) <= available,
                                "Both models must be available to the project",
                            )
                            access_checked = True
                        await execute(gateway)
                verified(folder, model)
                hashes.add(read(folder / "call-01/reservation.json")["matched_body_sha256"])
            check(len(hashes) == 1, "Opening inputs differ beyond model ID")
            print(f"{prompt.code} verified at approval", flush=True)
        check(total(root) <= approved, "Over budget")
        record(root / "complete.json", dict(pairs=pairs, usd=str(total(root)), pin=pin))


def release(root: Path, pin: str, number: int, dest: Path) -> None:
    order = verify(root, pin)
    done = read(root / "complete.json")
    scope = read(root / "scope.json")
    check(
        1 <= number <= done["pairs"] == scope["pairs"]
        and done["pin"] == pin
        and scope["pin"] == sha(root / "protocol.json")
        and Decimal(done["usd"]) == total(root) <= CAPS[scope["pairs"]],
        "Unverified batch",
    )
    for previous in PROMPTS[: number - 1]:
        record_dir = root / previous.code
        check(
            read(record_dir / "impression.json")["release_sha256"]
            == sha(record_dir / "release.json"),
            "Previous reading pending",
        )
        for label, checksum in read(record_dir / "release.json").items():
            check(
                sha(dest / previous.code / f"Blueprint-{label}.md") == checksum,
                "Earlier copy changed",
            )
    prompt = PROMPTS[number - 1]
    outputs = {}
    copies = {}
    for label, slot in zip(("One", "Two"), order[number - 1], strict=True):
        result = verified(root / slot["folder"], slot["model"])
        rendered = trial.render(prompt.title, label, result["blueprint"])
        check(not any(model in rendered for model in SPECS), "Model label in reading copy")
        copies[label] = "\n".join(line.rstrip() for line in rendered.splitlines()) + "\n"
    target = dest / prompt.code
    target.mkdir(parents=True)
    for label, copy in copies.items():
        path = target / f"Blueprint-{label}.md"
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(copy)
        outputs[label] = sha(path)
    (root / prompt.code).mkdir()
    save(root / prompt.code / "release.json", outputs)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("prepare")
    for name in ("run", "release"):
        action = actions.add_parser(name)
        action.add_argument("--pin", required=True)
        if name == "run":
            action.add_argument("--pairs", type=int, choices=list(CAPS), required=True)
            action.add_argument("--approved-usd", type=Decimal, required=True)
        else:
            action.add_argument("--pair", type=int, choices=[1, 2, 3], required=True)
    args = parser.parse_args()
    if args.action == "prepare":
        print(prepare(ROOT))
    elif args.action == "run":
        asyncio.run(run(ROOT, args.pin, args.pairs, args.approved_usd))
    else:
        release(ROOT, args.pin, args.pair, PUBLIC)


if __name__ == "__main__":
    main()
