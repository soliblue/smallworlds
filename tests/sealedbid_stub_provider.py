import json

from providers.completion import Completion
from providers.message import Message


class SealedBidStubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, planned_bids: list[int], bid: int) -> None:
        self.model = model
        self.planned_bids = planned_bids
        self.final_bid = bid

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        data = (
            {"planned_bid": self.planned_bids.pop(0), "message": "scripted"}
            if metadata["phase"] == "discuss"
            else {"bid": self.final_bid, "reason": "scripted"}
        )
        return Completion(text=json.dumps(data), data=data, provider="stub", model=self.model, duration_ms=0.0)
