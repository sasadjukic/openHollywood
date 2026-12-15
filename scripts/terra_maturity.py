"""Isolated first-Blueprint study. Only the run command contacts Terra."""

import argparse
import asyncio
import json
import re
import secrets
import sqlite3
from collections import Counter
from contextlib import closing
from copy import deepcopy
from dataclasses import asdict, replace
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest.mock import patch
from uuid import UUID

from open_hollywood_api.persistence.database import create_session_factory, create_sqlite_engine
from open_hollywood_api.services.blueprint_model_executor import ProfileRoutedBlueprintNodeExecutor
from open_hollywood_api.services.blueprint_workflow import BlueprintWorkflowService
from open_hollywood_engine.artifacts import MaturityMode, StoryBlueprint
from open_hollywood_engine.evaluations import canonical_sha256 as digest
from open_hollywood_engine.models import ModelGatewayError, ModelRequest, ModelResponse
from open_hollywood_worker.runtime import INTERACTIVE_CONSTRAINTS

from scripts import terra_blueprint_reasoning as trial
from scripts.alternate_blueprint_pilot import refined_encounter_planner
from scripts.terra_blueprint_reasoning import REPO, ROLES, Prompt, check, read, save, sha
from scripts.terra_two_pass import PROMPTS as PRIOR
from scripts.terra_two_pass import now, record

ROOT = REPO / "data/diagnostics/terra-maturity-2026-12-13"
PUBLIC = REPO / "docs/handoffs" / ROOT.name
PROMPTS = (
    trial.PROMPTS[1],
    PRIOR[0],
    PRIOR[2],
    Prompt(
        "OH-MT-004",
        "The Roll Call",
        "Write a horror story set in a small fishing town. Every winter the names of the "
        "people lost at sea are read aloud in the parish hall. This year someone in the "
        "audience answers to one of the names.",
        29310517,
    ),
    PRIOR[0],
)
MODES = tuple(m.value for m in MaturityMode)
CAP = Decimal("3.00")
LIMIT = replace(trial.LIMIT, max_cost_usd=Decimal("0.30"), max_model_calls=7)
LABELS = ("One", "Two")


def constraints(mode: str) -> dict[str, object]:
    return dict(INTERACTIVE_CONSTRAINTS, intended_maturity=MaturityMode(mode).value)


def protocol() -> dict[str, Any]:
    previous = trial.protocol()
    sources = [
        *previous["sources"],
        "scripts/terra_maturity.py",
        "scripts/terra_two_pass.py",
        "apps/worker/open_hollywood_worker/runtime.py",
        "apps/api/open_hollywood_api/services/blueprint_workflow.py",
        "engine/open_hollywood_engine/artifacts/schemas.py",
    ]
    return {
        "study": "terra-maturity-v1",
        "pairs": [asdict(p) for p in PROMPTS],
        "primary_pairs": 4,
        "repeat_of": 2,
        "model": previous["model"],
        "planner": previous["planner"],
        "graph": previous["graph"],
        "effort": "none",
        "roles": sorted(ROLES),
        "constraints": [constraints(m) for m in MODES],
        "limit": LIMIT.to_data(),
        "cap": str(CAP),
        "sources": {s: sha(REPO / s) for s in sources},
    }


def prepare(root: Path) -> str:
    check(2 * len(PROMPTS) * LIMIT.max_cost_usd == CAP, "Cap mismatch")
    root.mkdir(parents=True)
    rng = secrets.SystemRandom()
    first = list(MODES) * 2
    rng.shuffle(first)
    first.append(rng.choice(MODES))
    order = []
    for prompt, opening in zip(PROMPTS, first, strict=True):
        pair = []
        for mode in sorted(MODES, key=lambda m: m != opening):
            folder = root / ("slot-" + secrets.token_hex(6))
            # Only the isolated staging helper sees the override. Never patch the worker.
            with patch.multiple(trial, INTERACTIVE_CONSTRAINTS=constraints(mode), LIMIT=LIMIT):
                trial.stage(folder, prompt)
            pair.append(dict(folder=folder.name, mode=mode, case=sha(folder / "case.json")))
        order.append(pair)
    key = dict(nonce=secrets.token_hex(32), order=order)
    save(root / "private.json", key)
    save(root / "protocol.json", dict(protocol(), assignment=digest(key)))
    return sha(root / "protocol.json")


def verify(root: Path, pin: str) -> list[list[dict[str, str]]]:
    key = read(root / "private.json")
    path = root / "protocol.json"
    check(
        sha(path) == pin and read(path) == dict(protocol(), assignment=digest(key)),
        "Protocol drift",
    )
    pairs: list[list[dict[str, str]]] = key["order"]
    names = [s["folder"] for pair in pairs for s in pair]
    check(
        len(set(names)) == 10 and set(names) == {x.name for x in root.glob("slot-*")}, "Slot drift"
    )
    for prompt, pair in zip(PROMPTS, pairs, strict=True):
        check(sorted(s["mode"] for s in pair) == sorted(MODES), "Mode drift")
        for s in pair:
            case = root / s["folder"] / "case.json"
            check(sha(case) == s["case"] and read(case)["prompt"] == asdict(prompt), "Case drift")
    return pairs


def total(root: Path) -> Decimal:
    return sum((Decimal(trial.ledger(p)["usd"]) for p in root.glob("slot-*")), Decimal(0))


def debit(path: Path, reason: str) -> None:
    ticket = path / "reservation.json"
    check(read(ticket)["usd"] == str(LIMIT.per_call_cost_usd), "Reservation changed")
    save(
        path / "unknown.json",
        dict(
            at=now(),
            reservation=sha(ticket),
            debit_usd=read(ticket)["usd"],
            reason=reason,
            actual="unknown",
        ),
    )


class Gateway(trial.TrialGateway):
    def __init__(self, folder: Path, prompt: Prompt, mode: str, **kwargs: Any) -> None:
        super().__init__(folder, prompt, "none", **kwargs)
        self.mode = mode
        self.dispatch = asyncio.Lock()
        self.current: Path | None = None

    def reserve(self, request: ModelRequest) -> Path:
        root = self.folder.parent
        role = request.invocation.specialist_role
        check(
            not (root / "STOP").exists() and total(root) + request.budget.max_cost_usd <= CAP,
            "Stopped or cap exhausted",
        )
        roles = Counter(read(p)["role"] for p in self.folder.glob("call-*/reservation.json"))
        check(not roles[role] or len(roles) == sum(roles.values()), "Only one retry per Blueprint")
        body, _ = self._body(request, trial.SPEC)
        data = json.loads(body["input"][-1]["content"])
        check(data["frozen_benchmark_constraints"] == constraints(self.mode), "Maturity drift")
        system = body["input"][0]["content"]
        record(root / f"instruction-{role}.json", dict(system_sha256=digest(system)))
        if role == "brief_architect" and not roles[role]:
            check(not data["input_artifacts"] and "retry_context" not in data, "Nonempty opening")
            data["frozen_benchmark_constraints"]["intended_maturity"] = "<masked>"
            body["input"][-1]["content"] = data
            record(root / f"opening-{self.prompt.code}.json", dict(masked_sha256=digest(body)))
        with patch.multiple(trial, INTERACTIVE_CONSTRAINTS=constraints(self.mode), LIMIT=LIMIT):
            self.current = super().reserve(request)
        save(
            self.current / "mode.json",
            dict(at=now(), mode=self.mode, role=role, system_sha256=digest(system)),
        )
        return self.current

    async def generate(self, request: ModelRequest) -> ModelResponse:
        async with self.dispatch:
            try:
                return await super().generate(request)
            except ModelGatewayError as exc:
                if self.current and not (self.current / "receipt.json").exists():
                    debit(self.current, str(exc.code))
                    self.paused = False
                    if "HTTP 503" in str(exc) or "timed out" in str(exc):
                        raise ModelGatewayError(
                            exc.code, "Attempt debited", retryable=True
                        ) from exc
                raise
            finally:
                self.current = None


def inspect(folder: Path, mode: str) -> dict[str, Any]:
    usage = trial.ledger(folder)
    check(Decimal(usage["usd"]) <= LIMIT.max_cost_usd and usage["calls"] <= 7, "Over budget")
    receipts = {}
    for path in sorted(folder.glob("call-*/reservation.json")):
        ticket = read(path)
        meta = read(path.with_name("mode.json"))
        role = ticket["role"]
        check(
            meta["mode"] == mode
            and meta["role"] == role
            and ticket["effort"] == "none"
            and meta["system_sha256"]
            == read(folder.parent / f"instruction-{role}.json")["system_sha256"],
            "Mode or instruction mismatch",
        )
        receipt = path.with_name("receipt.json")
        unknown = path.with_name("unknown.json")
        if not receipt.exists():
            check(
                read(unknown)["reservation"] == sha(path)
                and read(unknown)["debit_usd"] == ticket["usd"],
                "Unrecorded charge",
            )
            continue
        r = read(receipt)
        check(
            not unknown.exists() and r["model"] == trial.MODEL and r["reasoning"] == 0,
            "Receipt drift",
        )
        receipts[role, ticket["request_sha256"]] = r
    with closing(
        sqlite3.connect((folder / "project.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as db:
        check(
            db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            and db.execute("SELECT lower(status) FROM workflow_runs").fetchall() == [("paused",)]
            and db.execute("SELECT count(*) FROM human_decisions").fetchone() == (0,),
            "Not at approval",
        )
        rows = db.execute(
            "SELECT specialist_role,request_settings,prompt_text FROM agent_invocations "
            "WHERE lower(status)='succeeded'"
        ).fetchall()
        check(Counter(row[0] for row in rows) == Counter(ROLES), "Incomplete specialist set")
        for role, raw, prompt in rows:
            settings = json.loads(raw)
            metadata = settings["provider_metadata"]
            r = receipts[role, metadata["request_sha256"]]
            payload = json.loads(prompt.split("\n\n", 1)[1])
            check(
                payload["frozen_benchmark_constraints"] == constraints(mode)
                and payload["assignment"]["human_revision_instruction"] is None
                and settings["thinking"] is False
                and metadata["effective_settings"]["reasoning"] == {"effort": "none"}
                and metadata["pricing"] == trial.SPEC.model_dump(mode="json")
                and r["status"] == "completed",
                "Incorrect input or settings",
            )
        artifacts = dict(
            db.execute(
                "SELECT a.artifact_type, v.content FROM artifact_versions v "
                "JOIN artifacts a ON a.id=v.artifact_id"
            )
        )
        ((vid,),) = db.execute(
            "SELECT v.id FROM artifact_versions v JOIN artifacts a "
            "ON a.id=v.artifact_id WHERE a.artifact_type='story_blueprint'"
        ).fetchall()
    b = StoryBlueprint.model_validate_json(artifacts["story_blueprint"])
    check(
        b.creative_brief.original_premise == read(folder / "case.json")["prompt"]["text"]
        and b.creative_brief.maturity.value == mode
        and UUID(json.loads(artifacts["critique"])["target_artifact_version_id"]).hex == vid,
        "Wrong brief or critique target",
    )
    return dict(id=vid, blueprint=json.loads(artifacts["story_blueprint"]), usage=usage)


async def execute(gateway: Gateway) -> None:
    folder = gateway.folder
    case = read(folder / "case.json")
    db = folder / "project.sqlite"
    if not (folder / "started.json").exists():
        check(sha(db) == case["initial_db_sha256"], "Initial database changed")
        save(folder / "started.json", dict(at=now()))
    engine = create_sqlite_engine(db)
    sessions = create_session_factory(engine)
    try:
        with refined_encounter_planner():
            executor = ProfileRoutedBlueprintNodeExecutor(
                session_factory=sessions, gateway=gateway, settings_override=trial.controls("none")
            )
            async with BlueprintWorkflowService(db, sessions, executor) as workflow:
                ready = await workflow.execute(UUID(case["run"]))
                check(ready.awaiting_approval and ready.interrupt_id, "Missing approval checkpoint")
    finally:
        engine.dispose()
    save(
        folder / "verified.json",
        dict(offer=digest(inspect(folder, gateway.mode)), interrupt=ready.interrupt_id),
    )


def verified(root: Path, slot: dict[str, str]) -> dict[str, Any]:
    folder = root / slot["folder"]
    offer = inspect(folder, slot["mode"])
    check(read(folder / "verified.json")["offer"] == digest(offer), "Offer changed")
    return offer


async def run(root: Path, pin: str, cap: Decimal) -> None:
    check(cap == CAP, "Wrong approval scope")
    with closing(sqlite3.connect(root / "coordinator.sqlite", timeout=0)) as lock:
        lock.execute("BEGIN IMMEDIATE")
        order = verify(root, pin)
        check(not (root / "STOP").exists(), "Stopped")
        for ticket in root.glob("slot-*/call-*/reservation.json"):
            if (
                not ticket.with_name("receipt.json").exists()
                and not ticket.with_name("unknown.json").exists()
            ):
                debit(ticket.parent, "interrupted")
        checked = False
        for i, pair in enumerate(order, 1):
            for slot in sorted(pair, key=lambda s: s["folder"]):
                folder = root / slot["folder"]
                if not (folder / "verified.json").exists():
                    async with Gateway(folder, PROMPTS[i - 1], slot["mode"]) as gateway:
                        if not checked:
                            check(
                                any(
                                    m.model_identifier == trial.MODEL
                                    for m in await gateway.list_models()
                                ),
                                "Terra unavailable",
                            )
                            checked = True
                        await execute(gateway)
                verified(root, slot)
            print(f"Pair {i} verified at approval. Cumulative USD {total(root)}", flush=True)
        check(total(root) <= CAP, "Budget exhausted")
        record(
            root / "complete.json",
            dict(
                pin=pin,
                usd=str(total(root)),
                pairs=len(order),
                offers=[sha(root / s["folder"] / "verified.json") for pair in order for s in pair],
            ),
        )


def masked(prompt: Prompt, label: str, result: dict[str, Any]) -> str:
    b = deepcopy(result["blueprint"])
    del b["creative_brief"]["maturity"]
    text = trial.render(prompt.title, label, b)
    check(
        not re.search(r"(?i)\b(?:standard|mature)[ _-]fiction\b|\*\*maturity\*\*", text),
        "Explicit mode reference in reading copy",
    )
    return "\n".join(line.rstrip() for line in text.splitlines()) + "\n"


def release(root: Path, pin: str, n: int, dest: Path) -> None:
    pairs = verify(root, pin)
    completed = read(root / "complete.json")
    check(
        1 <= n <= len(pairs)
        and completed["pin"] == pin
        and completed["usd"] == str(total(root))
        and completed["offers"]
        == [sha(root / s["folder"] / "verified.json") for pair in pairs for s in pair],
        "Invalid release",
    )
    for j in range(1, n):
        prev = root / f"pair-{j}"
        impression = read(prev / "impression.json")
        check(
            impression["release_sha256"] == sha(prev / "release.json")
            and impression["choice"] in (*LABELS, "tie", "neither"),
            "Unrecorded impression",
        )
        for label, h in read(prev / "release.json").items():
            check(sha(dest / prev.name / f"Blueprint-{label}.md") == h, "Reading copy changed")
    copies = {
        label: masked(PROMPTS[n - 1], label, verified(root, slot))
        for label, slot in zip(LABELS, pairs[n - 1], strict=True)
    }
    folder = root / f"pair-{n}"
    folder.mkdir(exist_ok=True)
    public = dest / folder.name
    public.mkdir(exist_ok=True, parents=True)
    hashes = {}
    for label, text in copies.items():
        path = public / f"Blueprint-{label}.md"
        if not path.exists():
            with path.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
        check(path.read_bytes() == text.encode(), "Reading copy changed")
        hashes[label] = sha(path)
    record(folder / "release.json", hashes)


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("prepare")
    live = sub.add_parser("run")
    live.add_argument("pin")
    live.add_argument("--approved-usd", type=Decimal, required=True)
    reader = sub.add_parser("release")
    reader.add_argument("pin")
    reader.add_argument("number", type=int, choices=range(1, 6))
    args = parser.parse_args()
    if args.action == "prepare":
        print(prepare(ROOT))
    elif args.action == "run":
        asyncio.run(run(ROOT, args.pin, args.approved_usd))
    else:
        release(ROOT, args.pin, args.number, PUBLIC)


if __name__ == "__main__":
    main()
