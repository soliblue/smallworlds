import asyncio
import json
import os
import time
import urllib.request
from pathlib import Path
from typing import Any

from providers.completion import Completion
from providers.message import Message


CODEX_TARGET_URL = "https://chatgpt.com/backend-api/codex/responses"


class CodexCLI:
    name = "codex_cli"

    def __init__(self, model: str, effort: str = "") -> None:
        self.model = model
        self.effort = effort

    async def complete(
        self, messages: list[Message], *, metadata: dict, schema: dict = {}
    ) -> Completion:
        system = "\n\n".join(m.content for m in messages if m.role == "system")
        user = "\n\n".join(m.content for m in messages if m.role != "system")
        started = time.monotonic()
        raw = await asyncio.to_thread(
            _complete_direct,
            self.model,
            self.effort,
            system,
            user,
            schema,
        )
        return Completion(
            text=raw["text"],
            data=json.loads(raw["text"]) if schema else {},
            provider=self.name,
            model=self.model,
            duration_ms=(time.monotonic() - started) * 1000,
            usage=raw.get("usage", {}),
            raw=raw,
        )


def _complete_direct(
    model: str,
    effort: str,
    instructions: str,
    prompt: str,
    schema: dict,
) -> dict[str, Any]:
    payload = json.dumps(_body(model, effort, instructions, prompt, schema)).encode()
    with urllib.request.urlopen(
        urllib.request.Request(
            os.environ.get("CODEX_DIRECT_URL", CODEX_TARGET_URL),
            data=payload,
            headers=_headers(len(payload)),
            method="POST",
        ),
        timeout=900,
    ) as response:
        return _read_stream(response)


def _body(
    model: str,
    effort: str,
    instructions: str,
    prompt: str,
    schema: dict,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": model,
        "instructions": instructions,
        "input": [
            {
                "type": "message",
                "role": "user",
                "content": [{"type": "input_text", "text": prompt}],
            }
        ],
        "store": False,
        "stream": True,
    }
    if effort:
        body["reasoning"] = {"effort": effort}
    if schema:
        body["text"] = {
            "format": {
                "type": "json_schema",
                "strict": True,
                "schema": schema,
                "name": "codex_output_schema",
            }
        }
    return body


def _headers(length: int) -> dict[str, str]:
    tokens = json.loads(
        (
            Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
            / "auth.json"
        ).read_text()
    )["tokens"]
    return {
        "authorization": "Bearer " + tokens["access_token"],
        "chatgpt-account-id": tokens["account_id"],
        "content-type": "application/json",
        "content-length": str(length),
        "accept": "text/event-stream",
        "user-agent": "simulations-direct/0",
    }


def _read_stream(lines: Any) -> dict[str, Any]:
    event = ""
    data_lines: list[str] = []
    events: list[str] = []
    text: list[str] = []
    completed: dict[str, Any] = {}
    for raw_line in lines:
        line = raw_line.decode(errors="replace").rstrip("\n")
        if line.startswith("event:"):
            event = line.split(":", 1)[1].strip()
        elif line.startswith("data:"):
            data_lines.append(line.split(":", 1)[1].strip())
        elif line == "" and data_lines:
            payload = json.loads("\n".join(data_lines))
            events.append(event or payload.get("type", ""))
            if payload.get("type") == "response.output_text.delta":
                text.append(payload.get("delta", ""))
            if payload.get("type") == "response.completed":
                completed = payload.get("response", {})
            event = ""
            data_lines = []
    if completed.get("status") != "completed":
        raise RuntimeError(json.dumps(completed.get("error", completed)))
    return {
        "text": "".join(text).strip(),
        "response_id": completed.get("id", ""),
        "status": completed.get("status", ""),
        "usage": completed.get("usage", {}),
        "events": events,
    }
