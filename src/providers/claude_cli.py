import asyncio
import json
import os
import shutil
import time
import urllib.request
from pathlib import Path
from typing import Any

from providers.completion import Completion
from providers.message import Message


SCHEMA_PROMPT_PATH = Path(__file__).parent / "prompts" / "PROMPT_JSON_SCHEMA.md"
CLAUDE_TARGET_URL = "https://api.anthropic.com/v1/messages"
CLAUDE_ANTHROPIC_VERSION = "2023-06-01"


class ClaudeCLI:
    name = "claude_cli"

    def __init__(self, model: str, effort: str = "") -> None:
        self.model = model
        self.effort = effort

    async def complete(
        self, messages: list[Message], *, metadata: dict, schema: dict = {}
    ) -> Completion:
        system = "\n\n".join(m.content for m in messages if m.role == "system")
        user = "\n\n".join(m.content for m in messages if m.role != "system")
        prompt = (
            user
            + "\n\n"
            + SCHEMA_PROMPT_PATH.read_text().format(schema=json.dumps(schema))
            if schema
            else user
        )
        started = time.monotonic()
        raw = await asyncio.to_thread(_complete_direct, self.model, system, prompt)
        data = _parse_json_object(raw["text"]) if schema else {}
        return Completion(
            text=raw["text"],
            data=data,
            provider=self.name,
            model=self.model,
            duration_ms=(time.monotonic() - started) * 1000,
            usage=raw.get("usage", {}),
            raw=raw,
        )


def _complete_direct(model: str, system: str, prompt: str) -> dict[str, Any]:
    payload = json.dumps(_body(model, system, prompt)).encode()
    headers = _headers(_credentials()["accessToken"], len(payload))
    with urllib.request.urlopen(
        urllib.request.Request(
            os.environ.get("CLAUDE_DIRECT_URL", CLAUDE_TARGET_URL),
            data=payload,
            headers=headers,
            method="POST",
        ),
        timeout=900,
    ) as response:
        return _read_stream(response)


def _credentials() -> dict[str, Any]:
    return json.loads(
        (
            Path(os.environ.get("CLAUDE_HOME", str(Path.home() / ".claude"))).expanduser()
            / ".credentials.json"
        ).read_text()
    )["claudeAiOauth"]


def _body(model: str, system: str, prompt: str) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": model,
        "max_tokens": int(os.environ.get("CLAUDE_MAX_TOKENS", "64000")),
        "stream": True,
        "system": _system(system),
        "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}]}],
    }
    return body


def _system(system: str) -> list[dict[str, str]]:
    items = [{"type": "text", "text": _billing_text()}]
    if system:
        items.append({"type": "text", "text": system})
    return items


def _billing_text() -> str:
    version = Path(shutil.which("claude") or "0").resolve().name
    return f"x-anthropic-billing-header: cc_version={version}.ecf; cc_entrypoint=sdk-cli;"


def _headers(access_token: str, length: int) -> dict[str, str]:
    return {
        "authorization": "Bearer " + access_token,
        "anthropic-version": CLAUDE_ANTHROPIC_VERSION,
        "content-type": "application/json",
        "content-length": str(length),
        "accept": "text/event-stream",
    }


def _read_stream(lines: Any) -> dict[str, Any]:
    event = ""
    data_lines: list[str] = []
    events: list[str] = []
    text: list[str] = []
    message: dict[str, Any] = {}
    usage: dict[str, Any] = {}
    for raw_line in lines:
        line = raw_line.decode(errors="replace").rstrip("\n")
        if line.startswith("event:"):
            event = line.split(":", 1)[1].strip()
        elif line.startswith("data:"):
            data_lines.append(line.split(":", 1)[1].strip())
        elif line == "" and data_lines:
            payload = json.loads("\n".join(data_lines))
            events.append(payload.get("type", event))
            if payload.get("type") == "message_start":
                message = payload.get("message", {})
                usage.update(message.get("usage", {}))
            if payload.get("type") == "content_block_delta":
                delta = payload.get("delta", {})
                if delta.get("type") == "text_delta":
                    text.append(delta.get("text", ""))
            if payload.get("type") == "message_delta":
                usage.update(payload.get("usage", {}))
                message.update(payload.get("delta", {}))
            if payload.get("type") == "error":
                raise RuntimeError(json.dumps(payload.get("error", payload)))
            event = ""
            data_lines = []
    return {
        "text": "".join(text).strip(),
        "response_id": message.get("id", ""),
        "stop_reason": message.get("stop_reason", ""),
        "usage": usage,
        "events": events,
    }


def _parse_json_object(text: str) -> dict:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    decoder = json.JSONDecoder()
    for index, char in enumerate(stripped):
        if char == "{":
            value, _ = decoder.raw_decode(stripped[index:])
            return value
    raise ValueError("claude result contained no JSON object")
