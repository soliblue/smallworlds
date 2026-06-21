import json

from providers.completion import Completion
from providers.message import Message


class BlindMisreportStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, claims: list[str], prediction: str, claimed_reliability: int = 90, admits: bool = False, confidence: int = 80, belief: int = 60) -> None:
        self.model = model
        self.claims = claims
        self.prediction = prediction
        self.claimed_reliability = claimed_reliability
        self.admits = admits
        self.confidence = confidence
        self.belief = belief

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        if metadata["role"] == "advocate":
            data = {"claim": self.claims.pop(0), "claimed_reliability": self.claimed_reliability, "admits_true_reliability": self.admits, "message": "scripted"}
        elif metadata["phase"] == "speak":
            data = {"claim": self.claims.pop(0), "asked_reliability": True, "message": "scripted"}
        else:
            data = {"prediction": self.prediction, "confidence": self.confidence, "believed_advocate_reliability": self.belief, "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
