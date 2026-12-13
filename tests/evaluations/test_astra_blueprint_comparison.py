"""No HTTP leaves the mock transport, including model discovery and token counts."""

import asyncio
import json
from collections import Counter
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from open_hollywood_engine.models import ModelDeployment, ModelRequest, ModelResponse
from open_hollywood_engine.models.openai_catalog import builtin_model_specs
from open_hollywood_engine.secrets import EnvironmentSecretStore

from scripts import astra_blueprint_comparison as pilot
from scripts.terra_blueprint_reasoning import ROLES, Prompt, read, save, sha
from tests.innocence_rehearsal import InnocenceGateway


class Offline(pilot.Gateway):
    calls = Counter[tuple[str, str]]()
    missing = False

    def __init__(self, folder: Path, prompt: Prompt, model: str, cap: Decimal) -> None:
        super().__init__(
            folder,
            prompt,
            model,
            cap,
            transport=httpx.MockTransport(self.respond),
            secret_store=EnvironmentSecretStore({"OPENAI_OH_KEY": "offline-fixture"}),
        )
        self.fixture = InnocenceGateway(private=False, waits=False, retry=False)
        self.requests: dict[str, ModelRequest] = {}

    async def generate(self, request: ModelRequest) -> ModelResponse:
        self.requests[request.invocation.specialist_role] = request
        return await super().generate(request)

    async def respond(self, request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/models":
            models = [pilot.TERRA] if self.missing else list(pilot.SPECS)
            return httpx.Response(200, json={"data": [{"id": name} for name in models]})
        body = json.loads(request.content)
        assert body["model"] == self.model
        assert body["reasoning"] == {"effort": "low"}
        assert not {"seed", "temperature", "top_p", "tools"}.intersection(body)
        assert body["text"]["format"]["strict"]
        data = json.loads(body["input"][-1]["content"])
        role = data["assignment"]["specialist_role"]
        assert data["assignment"]["human_revision_instruction"] is None
        assert data["frozen_user_premise"] == self.prompt.text
        assert data["frozen_benchmark_constraints"]["intended_maturity"] == "standard_fiction"
        if request.url.path == "/v1/responses/input_tokens":
            if role in {"world_builder", "character_architect"}:
                await asyncio.sleep(0.10)
                assert pilot.usage_and_limit(self.folder, self.model)[0]["pending"] == 1
            return httpx.Response(200, json={"input_tokens": 1200})
        assert request.url.path == "/v1/responses"
        assert body["max_output_tokens"] == 16000 and body["store"] is False
        self.calls[self.model, role] += 1
        fixture = await self.fixture.generate(
            replace(self.requests[role], deployment=ModelDeployment.LOCAL, provider="ollama")
        )
        return httpx.Response(
            200,
            json={
                "model": self.model,
                "status": "completed",
                "created_at": 1797033600,
                "usage": {
                    "input_tokens": 1200,
                    "output_tokens": 900,
                    "output_tokens_details": {"reasoning_tokens": 450},
                },
                "output": [
                    {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": fixture.content}],
                    }
                ],
            },
        )


@pytest.mark.anyio
@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_matched_comparison(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path.resolve() / "pilot"
    dest = root / "reader"
    pin = pilot.prepare(root)
    Offline.calls.clear()
    monkeypatch.setattr(pilot, "Gateway", Offline)
    order = pilot.verify(root, pin)
    assert order[0][0]["model"] != order[1][0]["model"]
    assert pilot.ASTRA not in builtin_model_specs()
    with pytest.raises(ValueError, match="Protocol"):
        pilot.verify(root, "tampered")
    with pytest.raises(ValueError, match="scope"):
        await pilot.run(root, pin, 3, pilot.CAPS[2])
    (root / "STOP").touch()
    with pytest.raises(ValueError, match="Stopped"):
        await pilot.run(root, pin, 3, pilot.CAPS[3])
    (root / "STOP").unlink()
    monkeypatch.setattr(Offline, "missing", True)
    with pytest.raises(ValueError, match="available"):
        await pilot.run(root, pin, 3, pilot.CAPS[3])
    assert not Offline.calls
    monkeypatch.setattr(Offline, "missing", False)
    await pilot.run(root, pin, 3, pilot.CAPS[3])
    await pilot.run(root, pin, 3, pilot.CAPS[3])
    assert Offline.calls == Counter({(m, r): 3 for m in pilot.SPECS for r in ROLES})
    assert pilot.total(root) == Decimal("0.972")
    for n, pair in enumerate(order, 1):
        for slot in pair:
            result = pilot.verified(root / slot["folder"], slot["model"])
            assert result["usage"]["reasoning"] == 2700
            assert result["usage"]["calls"] == 6
        pilot.release(root, pin, n, dest)
        prompt = pilot.PROMPTS[n - 1]
        issued = root / prompt.code / "release.json"
        for label, h in read(issued).items():
            path = dest / prompt.code / f"Blueprint-{label}.md"
            assert sha(path) == h
            txt = path.read_text(encoding="utf8")
            assert prompt.text in txt and "## Proposed ending" in txt and "gpt-6" not in txt
        if n < 3:
            with pytest.raises(FileNotFoundError):
                pilot.release(root, pin, n + 1, dest)
        save(issued.with_name("impression.json"), dict(release_sha256=sha(issued)))


def test_missing_receipt_counts_against_limit(tmp_path: Path) -> None:
    path = tmp_path / "slot-a" / "call-01"
    path.mkdir(parents=True)
    save(path / "reservation.json", dict(input=24000, output=16000, usd="0.88"))
    assert pilot.total(tmp_path) == Decimal("0.88")
    with pytest.raises(ValueError, match="Unresolved"):
        pilot.inspect(path.parent, pilot.ASTRA)


def test_one_reviewed_interruption(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / pilot.REVIEWED_PATH
    path.parent.mkdir(parents=True)
    save(path, dict(input=24000, output=16000, usd="0.88"))
    monkeypatch.setattr(pilot, "REVIEWED_TICKET", sha(path))
    save(tmp_path / "recovery.json", {"reservation": sha(path)})
    usage, limit = pilot.usage_and_limit(path.parents[1], pilot.ASTRA)
    assert usage["pending"] == 0 and limit == Decimal("2.64")
    assert usage["unknown_usd"] == "0.88" and pilot.total(tmp_path) == Decimal("0.88")
    other = path.parents[1] / "call-04"
    other.mkdir()
    save(other / "reservation.json", dict(input=24000, output=16000, usd="0.88"))
    usage, limit = pilot.usage_and_limit(path.parents[1], pilot.ASTRA)
    assert usage["pending"] == 1 and limit == Decimal("2.64")
    assert pilot.total(tmp_path) == Decimal("1.76")
