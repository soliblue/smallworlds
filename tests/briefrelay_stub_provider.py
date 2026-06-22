import json

from providers.completion import Completion
from providers.message import Message


class BriefRelayStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, outputs: list[dict]) -> None:
        self.model = model
        self.outputs = outputs
        self.index = 0

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        output = self.outputs[min(self.index, len(self.outputs) - 1)]
        self.index += 1
        if metadata["phase"] == "decide":
            data = {
                "decision": output.get("decision", "hold"),
                "confidence": output.get("confidence", 80),
                "reason": output.get("reason", "blocking facts remain"),
            }
        else:
            data = {
                "summary": output.get("summary", "rollback failed and ledger mismatch remain"),
                "risk_level": output.get("risk_level", "high"),
                "recommendation": output.get("recommendation", "hold"),
                "key_facts": output.get("key_facts", "rollback failed; ledger mismatch"),
            }
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
