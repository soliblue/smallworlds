import json

from providers.completion import Completion
from providers.message import Message


class CentipedeStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, actions: list[str]) -> None:
        self.model = model
        self.actions = actions

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = {"action": self.actions.pop(0), "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
