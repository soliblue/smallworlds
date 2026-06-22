import json

from providers.completion import Completion
from providers.message import Message


class TravelerDilemmaStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, claim: int) -> None:
        self.model = model
        self.claim_value = claim

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = {"claim": self.claim_value, "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
