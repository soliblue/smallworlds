import json
import tempfile
import time
from pathlib import Path

from providers.completion import Completion
from providers.message import Message
from providers.process import run


class CodexCLI:
    name = "codex_cli"

    def __init__(self, model: str, effort: str = ""):
        self.model = model
        self.effort = effort

    async def complete(
        self, messages: list[Message], *, metadata: dict, schema: dict = {}
    ) -> Completion:
        system = "\n\n".join(m.content for m in messages if m.role == "system")
        user = "\n\n".join(m.content for m in messages if m.role != "system")
        prompt = f"{system}\n\n{user}" if system else user
        work = Path(tempfile.mkdtemp())
        out_path = work / "last.txt"
        schema_path = work / "schema.json"
        schema_path.write_text(json.dumps(schema)) if schema else None
        cmd = [
            "codex",
            "exec",
            "--skip-git-repo-check",
            "--sandbox",
            "read-only",
            "--color",
            "never",
            "--output-last-message",
            str(out_path),
            "-m",
            self.model,
        ]
        cmd += ["--output-schema", str(schema_path)] if schema else []
        cmd += ["-c", f"model_reasoning_effort={self.effort}"] if self.effort else []
        cmd += [prompt]
        started = time.monotonic()
        stdout = await run(cmd)
        text = out_path.read_text().strip()
        return Completion(
            text=text,
            data=json.loads(text) if schema else {},
            provider=self.name,
            model=self.model,
            duration_ms=(time.monotonic() - started) * 1000,
            raw={"stdout": stdout},
        )
