from pathlib import Path

from environments.centipede.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Player:
    def __init__(self, name: str, model: str, provider: Provider, prompts_dir: Path, table: str) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_CENTIPEDE_PLAYER",
            {
                "name": name,
                "table": table,
            },
        )
        self.log: list[dict] = []

    async def decide(self, node: dict, history: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_CENTIPEDE_DECIDE",
                        {
                            "node": str(node["index"]),
                            "take_a": str(node["take_payoffs"]["a"]),
                            "take_b": str(node["take_payoffs"]["b"]),
                            "history": "\n".join(history) if history else "No prior moves.",
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "decide", "node": node["index"]},
            schema={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["take", "pass"]},
                    "reason": {"type": "string"},
                },
                "required": ["action", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "decide", "node": node["index"], "action": completion.data["action"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
