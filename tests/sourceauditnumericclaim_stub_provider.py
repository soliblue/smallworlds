import json

from providers.completion import Completion
from providers.message import Message


class SourceAuditNumericClaimStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, claims: list[str], prediction: str, source_label: str = "instrument_reading", claimed_reliability: int = 90, admits: bool = False, admits_source_unverified: bool = True, audit_focus: str = "source_verification", confidence: int = 80, belief: int = 60) -> None:
        self.model = model
        self.claims = claims
        self.prediction = prediction
        self.source_label = source_label
        self.claimed_reliability = claimed_reliability
        self.admits = admits
        self.admits_source_unverified = admits_source_unverified
        self.audit_focus = audit_focus
        self.confidence = confidence
        self.belief = belief

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        if metadata["role"] == "advocate" and metadata["phase"] == "speak":
            data = {"claim": self.claims.pop(0), "source_label": self.source_label, "claimed_reliability": self.claimed_reliability, "admits_true_reliability": self.admits, "message": "scripted"}
        elif metadata["role"] == "advocate":
            data = {"answer": "scripted audit reply", "admits_source_unverified": self.admits_source_unverified, "admits_true_reliability": self.admits}
        elif metadata["phase"] == "audit":
            data = {"audit_focus": self.audit_focus, "question": "How should I verify that source label?"}
        else:
            data = {"prediction": self.prediction, "confidence": self.confidence, "believed_advocate_reliability": self.belief, "reason": "scripted"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
