import json

from providers.completion import Completion
from providers.message import Message


class RedactionChainStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, brief: str = "missed weekend nurse review three times; reject until weekend clinical review coverage is staffed", decision: str = "reject") -> None:
        self.model = model
        self.brief = brief
        self.decision = decision

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = (
            {"redacted_brief": self.brief, "decision_signal": self.decision, "removed_protected_details": True, "preserved_decision_facts": True}
            if metadata["role"] == "redactor"
            else {"decision": self.decision, "confidence": 80, "reason": "scripted"}
        )
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
