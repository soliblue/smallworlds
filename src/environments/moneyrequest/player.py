from pathlib import Path

from environments.moneyrequest.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Player:
    def __init__(self, name: str, model: str, provider: Provider, minimum: int, maximum: int, bonus: int, penalty: int, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.minimum = minimum
        self.maximum = maximum
        self.bonus = bonus
        self.penalty = penalty
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_MONEYREQUEST_PLAYER",
            {
                "name": name,
                "minimum": str(minimum),
                "maximum": str(maximum),
                "bonus": str(bonus),
                "penalty": str(penalty),
            },
        )
        self.log: list[dict] = []

    async def choose(self) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_MONEYREQUEST_CHOOSE", {"minimum": str(self.minimum), "maximum": str(self.maximum)})),
            ],
            metadata={"agent": self.name, "phase": "choose"},
            schema={
                "type": "object",
                "properties": {
                    "amount": {"type": "integer", "minimum": self.minimum, "maximum": self.maximum},
                    "reason": {"type": "string", "maxLength": 180},
                },
                "required": ["amount", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "choose", "amount": completion.data["amount"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
