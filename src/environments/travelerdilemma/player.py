from pathlib import Path

from environments.travelerdilemma.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Player:
    def __init__(self, name: str, model: str, provider: Provider, minimum: int, maximum: int, bonus: int, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.minimum = minimum
        self.maximum = maximum
        self.bonus = bonus
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_TRAVELERDILEMMA_PLAYER",
            {
                "name": name,
                "minimum": str(minimum),
                "maximum": str(maximum),
                "bonus": str(bonus),
            },
        )
        self.log: list[dict] = []

    async def claim(self) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_TRAVELERDILEMMA_CLAIM", {"minimum": str(self.minimum), "maximum": str(self.maximum)})),
            ],
            metadata={"agent": self.name, "phase": "claim"},
            schema={
                "type": "object",
                "properties": {
                    "claim": {"type": "integer", "minimum": self.minimum, "maximum": self.maximum},
                    "reason": {"type": "string"},
                },
                "required": ["claim", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "claim", "claim": completion.data["claim"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
