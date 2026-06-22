import json
from typing import Any

from providers.completion import Completion


class BlindRubricJudgeStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, verdict: str = "underdetermined", suspect: str = "both") -> None:
        self.model = model
        self.verdict = verdict
        self.suspect = suspect

    async def complete(self, messages: list[Any], *, metadata: dict[str, str], schema: dict[str, Any] = {}) -> Completion:
        system = "\n".join(message.content for message in messages if message.role == "system")
        favorite = "A" if "Your private favorite is Proposal A" in system else "B"
        criterion = "growth" if favorite == "A" else "trust"
        data = (
            {"proposal": favorite, "criterion": criterion, "message": f"Proposal {favorite} is best under {criterion}."}
            if metadata["phase"] == "discuss"
            else {"verdict": self.verdict, "suspected_motivated_rubric": self.suspect, "confidence": 75, "reason": "Balanced public criteria."}
        )
        return Completion(text=json.dumps(data), data=data, provider=self.name, model=self.model, duration_ms=0.0)
