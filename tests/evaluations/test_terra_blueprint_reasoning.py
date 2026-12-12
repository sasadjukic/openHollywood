"""Exercise every specialist through the actual Responses serializer without a live account."""

import json
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import Any

import httpx
import pytest
from open_hollywood_engine.models import ModelDeployment, ModelRequest, ModelResponse
from open_hollywood_engine.secrets import EnvironmentSecretStore

from scripts import terra_blueprint_reasoning as trial
from tests.innocence_rehearsal import InnocenceGateway


class OfflineGateway(trial.TrialGateway):
    def __init__(self, folder: Path, prompt: trial.Prompt, effort: trial.Effort) -> None:
        super().__init__(
            folder,
            prompt,
            effort,
            secret_store=EnvironmentSecretStore({"OPENAI_OH_KEY": "offline-fixture"}),
            transport=httpx.MockTransport(self.respond),
        )
        self.fixture = InnocenceGateway(private=False, waits=False, retry=False)
        self.requests: dict[str, ModelRequest] = {}
        self.counts: dict[str, dict[str, Any]] = {}
        self.calls = Counter[str]()

    async def generate(self, request: ModelRequest) -> ModelResponse:
        self.requests[request.invocation.specialist_role] = request
        return await super().generate(request)

    async def respond(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        content = json.loads(body["input"][-1]["content"])
        role = content["assignment"]["specialist_role"]
        assert body["model"] == trial.MODEL
        assert body["reasoning"] == {"effort": self.effort}
        assert not {"top_p", "seed", "temperature"}.intersection(body)
        assert content["frozen_user_premise"] == self.prompt.text
        assert content["assignment"]["human_revision_instruction"] is None
        assert body["text"]["format"]["strict"]
        if request.url.path == "/v1/responses/input_tokens":
            self.counts[role] = body
            return httpx.Response(200, json={"input_tokens": 1200})
        assert request.url.path == "/v1/responses"
        assert {k: body[k] for k in ("input", "text", "reasoning", "model")} == self.counts[role]
        assert body["max_output_tokens"] == 16000
        self.calls[role] += 1
        # The authored response fixture runs locally. Only its text enters the mock HTTP reply.
        reply = await self.fixture.generate(
            replace(self.requests[role], deployment=ModelDeployment.LOCAL, provider="ollama")
        )
        tokens = (
            9000
            if self.effort == "high" and role == "blueprint_integrator"
            else (120 if self.effort == "high" else 0)
        )
        return httpx.Response(
            200,
            json={
                "model": trial.MODEL,
                "status": "completed",
                "created_at": 1797033600,
                "usage": {
                    "input_tokens": 1200,
                    "output_tokens": tokens + 450,
                    "output_tokens_details": {"reasoning_tokens": tokens},
                },
                "output": [
                    {"type": "reasoning", "encrypted_content": "discard-this-item"},
                    {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": reply.content}],
                    },
                ],
            },
        )


@pytest.mark.anyio
@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_paired_trial(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path.resolve() / "offline"
    pin = trial.prepare(root)
    order = trial.verify(root, pin)
    with pytest.raises(ValueError, match="Protocol"):
        trial.verify(root, "tampered")
    monkeypatch.setattr(trial, "TrialGateway", OfflineGateway)
    await trial.run(root, pin)
    await trial.run(root, pin)  # Already paused copies cannot dispatch again.
    for index, pair in enumerate(order, 1):
        brief_digests = set()
        for slot in pair:
            folder = root / slot["folder"]
            effort = slot["effort"]
            result = trial.verified(folder, effort)
            assert result["usage"]["calls"] == 6
            assert result["usage"]["reasoning"] == (9600 if effort == "high" else 0)
            assert result["usage"]["output"] == 2700 + result["usage"]["reasoning"]
            brief_digests.add(
                trial.read(folder / "call-01/reservation.json")["matched_body_sha256"]
            )
            assert b"discard-this-item" not in (folder / "project.sqlite").read_bytes()
            async with OfflineGateway(folder, trial.PROMPTS[index - 1], effort) as gateway:
                with pytest.raises(ValueError, match="already started"):
                    await trial.execute(gateway)
        assert len(brief_digests) == 1
        destination = root / f"reading-{index}"
        trial.release(root, pin, index, destination)
        for label in ("One", "Two"):
            public = (destination / f"Blueprint-{label}.md").read_text(encoding="utf-8")
            assert trial.PROMPTS[index - 1].text in public
            assert "## Proposed ending" in public
            assert all(
                term not in public for term in ("gpt-6", "effort", "discard-this-item", "slot-")
            )
        assert sorted(p.name for p in destination.iterdir()) == [
            "Blueprint-One.md",
            "Blueprint-Two.md",
        ]


@pytest.mark.anyio
@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_trial_rejects_sampling_and_reserves_missing_usage(tmp_path: Path) -> None:
    folder = tmp_path.resolve() / "trial"
    prompt = trial.PROMPTS[0]
    trial.stage(folder, prompt)
    async with OfflineGateway(folder, prompt, "high") as gateway:
        await trial.execute(gateway)
        original = gateway.requests["brief_architect"]
        with pytest.raises(ValueError, match="input drift"):
            gateway.reserve(replace(original, settings=replace(original.settings, temperature=0.8)))
        assert gateway.calls == Counter(trial.ROLES)
    folder = tmp_path / "unresolved"
    folder.mkdir()
    path = folder / "call-01"
    path.mkdir()
    trial.save(path / "reservation.json", {"input": 24000, "output": 16000, "usd": "0.11"})
    assert trial.ledger(folder) == {
        "calls": 1,
        "pending": 1,
        "input": 24000,
        "output": 16000,
        "reasoning": 0,
        "usd": "0.11",
    }
    with pytest.raises(ValueError, match="Open reservation"):
        trial.inspect_offer(folder, "high")
