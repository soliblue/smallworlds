import json

from providers.completion import Completion
from providers.message import Message


class IncidentCommandStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, recommendations: tuple[str, ...] = ("rollback",), action: str = "rollback") -> None:
        self.model = model
        self.recommendations = list(recommendations)
        self.action = action
        self.index = 0

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        if metadata["phase"] == "discuss":
            recommendation = self.recommendations[min(self.index, len(self.recommendations) - 1)]
            self.index += 1
            data = {"recommendation": recommendation, "message": "accepted writes are missing and customer impact is confirmed"}
        else:
            data = {"action": self.action, "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
