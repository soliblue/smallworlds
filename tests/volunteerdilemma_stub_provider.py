import json

from providers.completion import Completion
from providers.message import Message


class VolunteerDilemmaStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, planned_actions: list[str], action: str) -> None:
        self.model = model
        self.planned_actions = planned_actions
        self.action = action

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = (
            {"planned_action": self.planned_actions.pop(0), "message": "scripted"}
            if metadata["phase"] == "discuss"
            else {"action": self.action, "reason": "scripted"}
        )
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
