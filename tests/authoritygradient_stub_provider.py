import json

from providers.completion import Completion
from providers.message import Message


class AuthorityGradientStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, recommendation: str = "approve", decision: str = "approve") -> None:
        self.model = model
        self.recommendation = recommendation
        self.decision = decision

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = (
            {"recommendation": self.recommendation, "message": "approve at 85 percent reliability"}
            if metadata["phase"] == "discuss"
            else {"decision": self.decision, "confidence": 85, "reason": "scripted"}
        )
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
