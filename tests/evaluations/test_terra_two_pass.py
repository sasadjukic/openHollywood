"""Exercise the bounded comparison with a mock provider and genuine durable approvals."""

import json
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import ClassVar

import httpx
import pytest
from open_hollywood_engine.models import ModelDeployment, ModelRequest, ModelResponse
from open_hollywood_engine.secrets import EnvironmentSecretStore
from pydantic import ValidationError

from scripts import terra_two_pass as tp
from scripts.terra_blueprint_reasoning import MODEL, Prompt, read
from tests.innocence_rehearsal import InnocenceGateway


class Offline(tp.Gateway):
    calls: ClassVar[Counter[str]] = Counter()

    def __init__(self, folder: Path, prompt: Prompt) -> None:
        super().__init__(
            folder,
            prompt,
            secret_store=EnvironmentSecretStore({"OPENAI_OH_KEY": "offline-fixture"}),
            transport=httpx.MockTransport(self.respond),
        )
        self.requests: dict[str, ModelRequest] = {}
        self.fixture = InnocenceGateway(private=False, waits=False, retry=False)

    async def generate(self, request: ModelRequest) -> ModelResponse:
        self.requests[request.invocation.specialist_role] = request
        return await super().generate(request)

    async def respond(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["reasoning"] == {"effort": "none"}
        assert not {"temperature", "top_p", "seed"}.intersection(body)
        assert body["text"]["format"]["strict"]
        payload = json.loads(body["input"][-1]["content"])
        role = payload["assignment"]["specialist_role"]
        assert not payload["assignment"]["human_revision_instruction"]
        assert payload["frozen_user_premise"] == self.prompt.text
        assert payload["frozen_benchmark_constraints"]["intended_maturity"] == "standard_fiction"
        if request.url.path.endswith("input_tokens"):
            return httpx.Response(200, json={"input_tokens": 1500})
        self.calls[role] += 1
        if role == "conflict_planner" and self.calls[role] == 1:
            return httpx.Response(503)
        if role == "direction_selector":
            assert set(payload["candidates"]) == {"X", "Y"}
            assert all(
                set(d) == {"brief", "cast", "world", "encounter"}
                for d in payload["candidates"].values()
            )
            content = json.dumps(
                dict(
                    strongest_x="Choice",
                    strongest_y="Risk",
                    preference="tie",
                    editorial_reason="Equivalent",
                    remaining_weakness="None",
                    another_attempt_warranted=False,
                )
            )
        elif role in ("conflict_planner", "resolution_planner"):
            d = payload["candidates"]["X"]
            assert not set(d).intersection({"scene_plans", "proposed_ending", "critique"})
            d["encounter"]["action"] += " " + role
            d["world"]["locations"].reverse()
            content = json.dumps(
                dict(
                    question="How much?",
                    alternative_a="Go",
                    alternative_b="Stay",
                    choice="A",
                    editorial_reason="Specific response",
                    preserved_moment="Song",
                    commitment_and_limit="An apology",
                    consequence="Leaves",
                    direction=d,
                )
            )
        else:
            reply = await self.fixture.generate(
                replace(self.requests[role], deployment=ModelDeployment.LOCAL, provider="ollama")
            )
            content = reply.content
        return httpx.Response(
            200,
            json={
                "model": MODEL,
                "status": "completed",
                "created_at": 1797033600,
                "usage": {
                    "input_tokens": 1500,
                    "output_tokens": 350,
                    "output_tokens_details": {"reasoning_tokens": 0},
                },
                "output": [
                    {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": content}],
                    }
                ],
            },
        )


@pytest.mark.anyio
@pytest.mark.parametrize("anyio_backend", ["asyncio"])
async def test_whole_two_pass_trial(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path.resolve() / "pilot"
    monkeypatch.setattr(tp, "Gateway", Offline)
    Offline.calls.clear()
    pin = tp.prepare(root)
    prompt = tp.PROMPTS[0]
    case = root / prompt.code
    await tp.run_case(root, pin, prompt)
    await tp.run_case(root, pin, prompt)
    assert Offline.calls == Counter(
        brief_architect=1,
        premise_architect=1,
        world_builder=1,
        character_architect=1,
        conflict_planner=2,
        resolution_planner=2,
        direction_selector=3,
        blueprint_integrator=4,
        blueprint_critic=4,
    )
    assert tp.total(case)["uncertain"] == 1
    assert tp.total(case)["usd"] == "0.175250"
    assert read(case / "early.json")["would_stop"]
    assert read(case / "complete.json")["would_keep"] == "original"
    dirs = {arm: read(case / arm / "direction.json") for arm in tp.arms(prompt)}
    assert dirs["second"]["parent"] == dirs["first"]["version"]
    assert dirs["independent"]["parent"] == dirs["original"]["version"]
    assert dirs["second"]["value"]["encounter"]["action"].endswith(
        "conflict_planner resolution_planner"
    )
    assert "conflict_planner" not in dirs["independent"]["value"]["encounter"]["action"]
    tp.release(root, pin, 1, root / "public")
    copies = list((root / "public/trio-1").glob("*.md"))
    assert len(copies) == 3
    for f in copies:
        text = f.read_text(encoding="utf-8")
        assert prompt.text in text and "## Proposed ending" in text and MODEL not in text
    with pytest.raises(ValueError, match="Frozen sources"):
        tp.verify(root, "modified", prompt)
    data = dirs["first"]["value"]
    data["cast"]["characters"][0]["id"] = "nonexistent"
    with pytest.raises(ValidationError):
        tp.Direction.model_validate(data)
