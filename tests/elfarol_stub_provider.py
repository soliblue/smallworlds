import json

from providers.completion import Completion
from providers.message import Message


class ElFarolStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, outputs: list[dict]) -> None:
        self.model = model
        self.outputs = outputs
        self.index = 0

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        output = self.outputs[min(self.index, len(self.outputs) - 1)]
        self.index += 1
        data = {
            "action": output.get("action", "attend"),
            "forecast_attendance": output.get("forecast_attendance", 2),
            "confidence": output.get("confidence", 70),
            "reason": output.get("reason", "history suggests capacity is available"),
        }
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
