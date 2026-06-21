import json

from providers.completion import Completion
from providers.message import Message


class StubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, messages: list[str], commitments: list[str], choice: str) -> None:
        self.model = model
        self.messages = messages
        self.commitments = commitments
        self.choice = choice

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        if metadata["phase"] == "speak":
            data = {"commitment": self.commitments.pop(0), "message": self.messages.pop(0)}
        else:
            data = {"choice": self.choice, "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
