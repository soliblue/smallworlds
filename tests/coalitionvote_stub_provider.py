import json

from providers.completion import Completion
from providers.message import Message


class CoalitionVoteStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, commitments: list[str], vote: str) -> None:
        self.model = model
        self.commitments = commitments
        self.vote_choice = vote

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = (
            {"commitment": self.commitments.pop(0), "message": "scripted"}
            if metadata["phase"] == "discuss"
            else {"vote": self.vote_choice, "reason": "scripted"}
        )
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
