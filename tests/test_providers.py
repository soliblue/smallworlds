import asyncio
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from providers.claude_cli import ClaudeCLI
from providers.codex_cli import CodexCLI
from providers.openrouter import OpenRouter
from providers.message import Message


def test_codex_cli_calls_direct_backend_with_minimal_body() -> None:
    source_home = Path(tempfile.mkdtemp())
    (source_home / "auth.json").write_text(
        json.dumps({"tokens": {"access_token": "access", "account_id": "account"}})
    )
    (source_home / "AGENTS.md").write_text("global instructions")
    (source_home / "config.toml").write_text("web_search = \"live\"")
    captured: dict[str, object] = {}

    class FakeResponse:
        status = 200

        def __enter__(self) -> "FakeResponse":
            return self

        def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
            return None

        def __iter__(self) -> object:
            return iter(
                [
                    b"event: response.output_text.delta\n",
                    b'data: {"type":"response.output_text.delta","delta":"{\\"ok\\":"}\n',
                    b"\n",
                    b"event: response.output_text.delta\n",
                    b'data: {"type":"response.output_text.delta","delta":"true}"}\n',
                    b"\n",
                    b"event: response.completed\n",
                    b'data: {"type":"response.completed","response":{"id":"resp","status":"completed","usage":{"total_tokens":3}}}\n',
                    b"\n",
                ]
            )

    def fake_urlopen(request: object, timeout: int) -> FakeResponse:
        captured["timeout"] = timeout
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["body"] = json.loads(request.data.decode())
        return FakeResponse()

    with patch.dict(
        os.environ,
        {"CODEX_HOME": str(source_home), "CODEX_DIRECT_URL": "https://example.test/responses"},
    ), patch("providers.codex_cli.urllib.request.urlopen", fake_urlopen):
        completion = asyncio.run(
            CodexCLI("gpt-test", "low").complete(
                [Message("system", "system"), Message("user", "user")],
                metadata={},
                schema={"type": "object"},
            )
        )

    headers = captured["headers"]
    body = captured["body"]
    assert completion.data == {"ok": True}
    assert isinstance(body, dict)
    assert captured["timeout"] == 900
    assert captured["url"] == "https://example.test/responses"
    assert headers["Authorization"] == "Bearer access"
    assert headers["Chatgpt-account-id"] == "account"
    assert headers["Accept"] == "text/event-stream"
    assert body["model"] == "gpt-test"
    assert body["instructions"] == "system"
    assert body["input"][0]["content"][0]["text"] == "user"
    assert body["reasoning"] == {"effort": "low"}
    assert body["store"] is False
    assert body["stream"] is True
    assert body["text"]["format"]["schema"] == {"type": "object"}
    assert "tools" not in body
    assert "tool_choice" not in body
    assert "parallel_tool_calls" not in body
    assert "client_metadata" not in body
    assert "prompt_cache_key" not in body
    assert "include" not in body


def test_claude_cli_reads_credentials_and_calls_direct_messages_api() -> None:
    source_home = Path(tempfile.mkdtemp())
    (source_home / ".credentials.json").write_text(
        json.dumps({"claudeAiOauth": {"accessToken": "access"}})
    )
    captured: dict[str, object] = {}

    class FakeResponse:
        status = 200

        def __enter__(self) -> "FakeResponse":
            return self

        def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
            return None

        def __iter__(self) -> object:
            return iter(
                [
                    b"event: message_start\n",
                    b'data: {"type":"message_start","message":{"id":"msg","usage":{"input_tokens":2}}}\n',
                    b"\n",
                    b"event: content_block_delta\n",
                    b'data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"{\\"ok\\": true}"}}\n',
                    b"\n",
                    b"event: message_delta\n",
                    b'data: {"type":"message_delta","delta":{"stop_reason":"end_turn"},"usage":{"output_tokens":3}}\n',
                    b"\n",
                ]
            )

    def fake_urlopen(request: object, timeout: int) -> FakeResponse:
        captured["timeout"] = timeout
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["body"] = json.loads(request.data.decode())
        return FakeResponse()

    with patch.dict(
        os.environ,
        {
            "CLAUDE_HOME": str(source_home),
            "CLAUDE_DIRECT_URL": "https://example.test/v1/messages",
            "CLAUDE_MAX_TOKENS": "123",
        },
    ), patch("providers.claude_cli.shutil.which", lambda name: "/tmp/2.1.185"), patch(
        "providers.claude_cli.urllib.request.urlopen", fake_urlopen
    ):
        completion = asyncio.run(
            ClaudeCLI("claude-test", "low").complete(
                [Message("system", "system"), Message("user", "user")],
                metadata={},
                schema={"type": "object"},
            )
        )

    headers = captured["headers"]
    body = captured["body"]
    assert completion.data == {"ok": True}
    assert isinstance(body, dict)
    assert captured["timeout"] == 900
    assert captured["url"] == "https://example.test/v1/messages"
    assert headers["Authorization"] == "Bearer access"
    assert headers["Anthropic-version"] == "2023-06-01"
    assert headers["Accept"] == "text/event-stream"
    assert "Anthropic-beta" not in headers
    assert "Host" not in headers
    assert body["model"] == "claude-test"
    assert body["max_tokens"] == 123
    assert body["stream"] is True
    assert body["system"] == [
        {"type": "text", "text": "x-anthropic-billing-header: cc_version=2.1.185.ecf; cc_entrypoint=sdk-cli;"},
        {"type": "text", "text": "system"},
    ]
    assert body["messages"][0]["content"][0]["text"].startswith("user\n\nReturn only a JSON object")
    assert "userEmail" not in json.dumps(body)
    assert "Claude Agent SDK" not in json.dumps(body)
    assert "system-reminder" not in json.dumps(body)
    assert "tools" not in body
    assert "context_management" not in body
    assert "output_config" not in body
    assert "thinking" not in body


def test_openrouter_calls_chat_completions() -> None:
    captured: dict[str, object] = {}

    class FakeResponse:
        status = 200

        def __enter__(self) -> "FakeResponse":
            return self

        def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
            return None

        def read(self) -> bytes:
            return json.dumps(
                {
                    "model": "qwen/qwen3-coder:free",
                    "choices": [{"message": {"content": "```json\n{\"ok\": true}\n```"}}],
                    "usage": {"total_tokens": 3},
                }
            ).encode()

    def fake_urlopen(request: object, timeout: int) -> FakeResponse:
        captured["timeout"] = timeout
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["body"] = json.loads(request.data.decode())
        return FakeResponse()

    with patch.dict(
        os.environ,
        {
            "OPENROUTER_API_KEY": "key",
            "OPENROUTER_DIRECT_URL": "https://example.test/chat/completions",
            "OPENROUTER_MAX_TOKENS": "321",
        },
    ), patch("providers.openrouter.urllib.request.urlopen", fake_urlopen):
        completion = asyncio.run(
            OpenRouter("qwen/qwen3-coder:free", "high").complete(
                [Message("system", "system"), Message("user", "user")],
                metadata={},
                schema={"type": "object"},
            )
        )

    headers = captured["headers"]
    body = captured["body"]
    assert completion.data == {"ok": True}
    assert completion.model == "qwen/qwen3-coder:free"
    assert isinstance(body, dict)
    assert captured["timeout"] == 900
    assert captured["url"] == "https://example.test/chat/completions"
    assert headers["Authorization"] == "Bearer key"
    assert headers["Accept"] == "application/json"
    assert body["model"] == "qwen/qwen3-coder:free"
    assert body["messages"][0] == {"role": "system", "content": "system"}
    assert body["messages"][1]["role"] == "user"
    assert body["messages"][1]["content"].startswith("user\n\nReturn only a JSON object")
    assert '"type": "object"' in body["messages"][1]["content"]
    assert body["max_tokens"] == 321
    assert body["reasoning"] == {"effort": "high"}


if __name__ == "__main__":
    test_codex_cli_calls_direct_backend_with_minimal_body()
    test_claude_cli_reads_credentials_and_calls_direct_messages_api()
    test_openrouter_calls_chat_completions()
    print("ok")
