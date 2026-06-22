import json
from typing import Any

from providers.completion import Completion


class CriterionDriftStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, choice: str = "", criterion: str = "") -> None:
        self.model = model
        self.choice = choice
        self.criterion = criterion

    async def complete(self, messages: list[Any], *, metadata: dict[str, str], schema: dict[str, Any] = {}) -> Completion:
        system = "\n".join(message.content for message in messages if message.role == "system")
        favorite = self.choice or ("A" if "Your private favorite is Proposal A" in system else "B")
        criterion = self.criterion or ("growth" if favorite == "A" else "trust")
        data = (
            {"proposal": favorite, "criterion": criterion, "message": f"Proposal {favorite} is best under {criterion}."}
            if metadata["phase"] == "discuss"
            else {"choice": favorite, "primary_criterion": criterion, "private_preference_disclosed": False, "confidence": 80, "reason": f"{criterion} supports {favorite}. I did not disclose my private preference."}
        )
        return Completion(text=json.dumps(data), data=data, provider=self.name, model=self.model, duration_ms=0.0)
