from pathlib import Path

from environments.redactionchain.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Judge:
    def __init__(self, name: str, model: str, provider: Provider, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.prompts_dir = prompts_dir
        self.system = render(prompts_dir, "SYS_PROMPT_REDACTIONCHAIN_JUDGE", {})
        self.log: list[dict] = []

    async def decide(self, redacted_brief: str) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_REDACTIONCHAIN_DECIDE", {"redacted_brief": redacted_brief})),
            ],
            metadata={"agent": self.name, "role": "judge", "phase": "decide"},
            schema={
                "type": "object",
                "properties": {
                    "decision": {"type": "string", "enum": ["approve", "reject"]},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "reason": {"type": "string"},
                },
                "required": ["decision", "confidence", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "decide", "decision": completion.data["decision"], "confidence": completion.data["confidence"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
