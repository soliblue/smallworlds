import json

from providers.completion import Completion
from providers.message import Message


class MoneyRequestStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, request: int) -> None:
        self.model = model
        self.request_value = request

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = {"request": self.request_value, "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
