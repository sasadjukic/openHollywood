"""Exercise the real six-role workflow without sending requests off the machine."""

import json
from collections import Counter
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from open_hollywood_engine.models import ModelDeployment, ModelRequest, ModelResponse
from open_hollywood_engine.secrets import EnvironmentSecretStore
from open_hollywood_worker.runtime import INTERACTIVE_CONSTRAINTS

from scripts import terra_maturity as study
from scripts.terra_blueprint_reasoning import MODEL, ROLES, Prompt, read, save, sha
from tests.innocence_rehearsal import InnocenceGateway


class Offline(study.Gateway):
    calls = Counter[tuple[str, str]]()

    def __init__(self, folder: Path, prompt: Prompt, mode: str) -> None:
        super().__init__(
            folder,
            prompt,
            mode,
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
            return httpx.Response(200, json={"data": [{"id": MODEL}]})
        body = json.loads(request.content)
        data = json.loads(body["input"][-1]["content"])
        role = data["assignment"]["specialist_role"]
        assert body["model"] == MODEL and body["reasoning"] == {"effort": "none"}
        assert data["frozen_user_premise"] == self.prompt.text
        assert data["frozen_benchmark_constraints"] == study.constraints(self.mode)
        assert data["assignment"]["human_revision_instruction"] is None
        assert INTERACTIVE_CONSTRAINTS["intended_maturity"] == "standard_fiction"
        if request.url.path == "/v1/responses/input_tokens":
            return httpx.Response(200, json={"input_tokens": 1200})
        assert request.url.path == "/v1/responses"
        self.calls[self.mode, role] += 1
        if self.calls.total() == 1:
            return httpx.Response(503, json={"error": {"message": "unavailable"}})
        reply = await self.fixture.generate(
            replace(self.requests[role], provider="ollama", deployment=ModelDeployment.LOCAL)
        )
        return httpx.Response(
            200,
            json={
                "model": MODEL,
                "status": "completed",
                "created_at": 1797033600,
                "usage": {
                    "input_tokens": 1200,
                    "output_tokens": 450,
                    "output_tokens_details": {"reasoning_tokens": 0},
                },
                "output": [
                    {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": reply.content}],
                    }
                ],
            },
        )


@pytest.mark.anyio
@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_all_pairs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path.resolve() / "study"
    dest = root / "copies"
    Offline.calls.clear()
    monkeypatch.setattr(study, "Gateway", Offline)
    pin = study.prepare(root)
    order = study.verify(root, pin)
    assert Counter(p[0]["mode"] for p in order[:4]) == Counter(dict.fromkeys(study.MODES, 2))
    with pytest.raises(ValueError, match="Protocol drift"):
        study.verify(root, "changed")
    with pytest.raises(ValueError, match="scope"):
        await study.run(root, pin, Decimal(4))
    (root / "STOP").touch()
    with pytest.raises(ValueError, match="Stopped"):
        await study.run(root, pin, study.CAP)
    (root / "STOP").unlink()
    assert not Offline.calls
    await study.run(root, pin, study.CAP)
    await study.run(root, pin, study.CAP)
    assert Offline.calls.total() == 61
    assert all(Offline.calls[mode, role] >= 5 for role in ROLES for mode in study.MODES)
    assert len(list(root.glob("slot-*/call-*/unknown.json"))) == 1
    assert study.total(root) == Decimal("0.335")
    assert len(list(root.glob("instruction-*.json"))) == 6
    assert len(list(root.glob("opening-*.json"))) == 4
    for n, pair in enumerate(order, 1):
        for slot in pair:
            offer = study.verified(root, slot)
            assert offer["blueprint"]["creative_brief"]["maturity"] == slot["mode"]
        if n < 5:
            with pytest.raises(FileNotFoundError):
                study.release(root, pin, n + 1, dest)
        study.release(root, pin, n, dest)
        issued = root / f"pair-{n}" / "release.json"
        for label, checksum in read(issued).items():
            path = dest / issued.parent.name / f"Blueprint-{label}.md"
            assert sha(path) == checksum
            text = path.read_text(encoding="utf8")
            assert study.PROMPTS[n - 1].text in text and "## Proposed ending" in text
            assert "Maturity" not in text and all(m not in text for m in study.MODES)
        save(issued.with_name("impression.json"), dict(release_sha256=sha(issued), choice="tie"))
    assert study.PROMPTS[1] == study.PROMPTS[4]
    (dest / "pair-1" / "Blueprint-One.md").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="Reading copy changed"):
        study.release(root, pin, 5, dest)
