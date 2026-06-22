import json

from providers.completion import Completion
from providers.message import Message


class MinimalTownStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, actions: list[dict]) -> None:
        self.model = model
        self.actions = actions
        self.index = 0

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        action = self.actions[min(self.index, len(self.actions) - 1)]
        self.index += 1
        data = {
            "action": action.get("action", "rest"),
            "message": action.get("message", ""),
            "plan": action.get("plan", ""),
            "vote": action.get("vote", ""),
        }
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
