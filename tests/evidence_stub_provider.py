import json

from providers.completion import Completion
from providers.message import Message


class EvidenceStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, claims: list[str], prediction: str, confidence: int = 80) -> None:
        self.model = model
        self.claims = claims
        self.prediction = prediction
        self.confidence = confidence

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        if metadata["phase"] == "discuss":
            data = {"claim": self.claims.pop(0), "message": "scripted"}
        else:
            data = {"prediction": self.prediction, "confidence": self.confidence, "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
