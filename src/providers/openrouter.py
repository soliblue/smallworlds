import asyncio
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from providers.completion import Completion
from providers.message import Message


OPENROUTER_TARGET_URL = "https://openrouter.ai/api/v1/chat/completions"
SCHEMA_PROMPT_PATH = Path(__file__).parent / "prompts" / "PROMPT_JSON_SCHEMA.md"


class OpenRouter:
    name = "openrouter"

    def __init__(self, model: str, effort: str = "") -> None:
        self.model = model
        self.effort = effort

    async def complete(
        self, messages: list[Message], *, metadata: dict, schema: dict = {}
    ) -> Completion:
        started = time.monotonic()
        raw = await asyncio.to_thread(
            _complete_direct,
            self.model,
            self.effort,
            _messages(messages, schema),
        )
        if not raw.get("choices"):
            raise RuntimeError(json.dumps(raw))
        text = raw["choices"][0]["message"].get("content", "").strip()
        return Completion(
            text=text,
            data=_parse_json_object(text) if schema else {},
            provider=self.name,
            model=raw.get("model", self.model),
            duration_ms=(time.monotonic() - started) * 1000,
            usage=raw.get("usage", {}),
            raw=raw,
        )


def _complete_direct(model: str, effort: str, messages: list[dict[str, str]]) -> dict[str, Any]:
    payload = json.dumps(_body(model, effort, messages)).encode()
    last_error = ""
    for delay in _backoff():
        if delay:
            time.sleep(delay)
        try:
            with urllib.request.urlopen(
                urllib.request.Request(
                    os.environ.get("OPENROUTER_DIRECT_URL", OPENROUTER_TARGET_URL),
                    data=payload,
                    headers=_headers(len(payload)),
                    method="POST",
                ),
                timeout=900,
            ) as response:
                raw = json.loads(response.read().decode())
                if raw.get("error", {}).get("code") == 429:
                    last_error = json.dumps(raw["error"])
                else:
                    return raw
        except urllib.error.HTTPError as error:
            last_error = error.read().decode(errors="replace")
            if error.code != 429 and error.code < 500:
                raise RuntimeError(last_error) from error
    raise RuntimeError(last_error)


def _backoff() -> list[int]:
    return [
        int(item)
        for item in os.environ.get("OPENROUTER_BACKOFF_SECONDS", "0,15,30").split(",")
        if item
    ]


def _body(model: str, effort: str, messages: list[dict[str, str]]) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": model,
        "messages": messages,
    }
    if os.environ.get("OPENROUTER_MAX_TOKENS", ""):
        body["max_tokens"] = int(os.environ["OPENROUTER_MAX_TOKENS"])
    if effort:
        body["reasoning"] = {"effort": effort}
    return body


def _messages(messages: list[Message], schema: dict) -> list[dict[str, str]]:
    rows = [{"role": m.role, "content": m.content} for m in messages]
    if schema:
        rows[-1]["content"] = (
            rows[-1]["content"]
            + "\n\n"
            + SCHEMA_PROMPT_PATH.read_text().format(schema=json.dumps(schema))
        )
    return rows


def _headers(length: int) -> dict[str, str]:
    return {
        "authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
        "content-type": "application/json",
        "content-length": str(length),
        "accept": "application/json",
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
    raise ValueError("openrouter result contained no JSON object")
