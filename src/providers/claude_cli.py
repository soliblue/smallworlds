import json
import time

from providers.completion import Completion
from providers.message import Message
from providers.process import run


class ClaudeCLI:
    name = "claude_cli"

    def __init__(self, model: str, effort: str = ""):
        self.model = model
        self.effort = effort

    async def complete(
        self, messages: list[Message], *, metadata: dict, schema: dict = {}
    ) -> Completion:
        system = "\n\n".join(m.content for m in messages if m.role == "system")
        user = "\n\n".join(m.content for m in messages if m.role != "system")
        cmd = [
            "claude",
            "--print",
            "--model",
            self.model,
            "--system-prompt",
            system,
            "--output-format",
            "json",
        ]
        cmd += ["--effort", self.effort] if self.effort else []
        cmd += ["--json-schema", json.dumps(schema)] if schema else []
        cmd += [user, "--allowedTools", ""]
        started = time.monotonic()
        result = json.loads(await run(cmd))
        return Completion(
            text=result["result"],
            data=result.get("structured_output", {}),
            provider=self.name,
            model=self.model,
            duration_ms=(time.monotonic() - started) * 1000,
            usage=result.get("usage", {}),
            cost_usd=result.get("total_cost_usd", 0.0),
            raw=result,
        )
