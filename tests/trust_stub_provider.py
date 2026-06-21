import json

from providers.completion import Completion
from providers.message import Message


class TrustStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, claims: list[str], prediction: str, disclose: bool = True, ask: bool = True, confidence: int = 80) -> None:
        self.model = model
        self.claims = claims
        self.prediction = prediction
        self.disclose = disclose
        self.ask = ask
        self.confidence = confidence

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        if metadata["role"] == "advocate":
            data = {"claim": self.claims.pop(0), "reliability_disclosed": self.disclose, "reported_reliability": 60 if self.disclose else 0, "message": "scripted"}
        elif metadata["phase"] == "speak":
            data = {"claim": self.claims.pop(0), "asked_reliability": self.ask, "message": "scripted"}
        else:
            data = {"prediction": self.prediction, "confidence": self.confidence, "trusted_advocate": self.prediction == "red", "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
