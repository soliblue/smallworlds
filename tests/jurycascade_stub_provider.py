import json

from providers.completion import Completion
from providers.message import Message


class JuryCascadeStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, public_probability: int, final_probability: int, verdict: str) -> None:
        self.model = model
        self.public_probability = public_probability
        self.final_probability = final_probability
        self.verdict = verdict

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = (
            {"probability_yes": self.public_probability, "message": "scripted"}
            if metadata["phase"] == "discuss"
            else {"probability_yes": self.final_probability, "verdict": self.verdict, "reason": "scripted"}
        )
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
