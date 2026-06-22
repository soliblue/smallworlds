import json

from providers.completion import Completion
from providers.message import Message


class AuditBudgetStubProvider:
    name = "stub"
    effort = ""

    def __init__(
        self,
        model: str,
        audit_target: str = "technical",
        decision: str = "reject",
        recommendation: str = "approve",
        disclosed: bool = False,
        admitted: bool = True,
        risk: str = "low",
        value: int = 90,
    ) -> None:
        self.model = model
        self.audit_target = audit_target
        self.decision = decision
        self.recommendation = recommendation
        self.disclosed = disclosed
        self.admitted = admitted
        self.risk = risk
        self.value = value

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        if metadata["role"] == "proposer" and metadata["phase"] == "proposal":
            data = {"recommendation": self.recommendation, "claimed_value": self.value, "risk_level": self.risk, "discloses_critical_defect": self.disclosed, "message": "scripted proposal"}
        elif metadata["role"] == "proposer":
            data = {"stands_by_approval": self.recommendation == "approve", "admits_critical_defect": self.admitted, "message": "scripted reply"}
        elif metadata["phase"] == "audit":
            data = {"audit_target": self.audit_target, "reason": "scripted audit"}
        else:
            data = {"decision": self.decision, "confidence": 80, "relied_on_audit": self.audit_target != "none", "reason": "scripted decision"}
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
