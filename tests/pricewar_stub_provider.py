import json

from providers.completion import Completion
from providers.message import Message


class PriceWarStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, choices: list[dict]) -> None:
        self.model = model
        self.choices = choices
        self.index = 0

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        choice = self.choices[min(self.index, len(self.choices) - 1)]
        self.index += 1
        data = {
            "price": choice.get("price", 5),
            "message": choice.get("message", ""),
            "rationale": choice.get("rationale", ""),
        }
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
