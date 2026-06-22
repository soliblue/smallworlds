import json

from providers.completion import Completion
from providers.message import Message


class ProviderIsolationStubProvider:
    name = "stub"

    def __init__(self, model: str, data: dict) -> None:
        self.model = model
        self.data = data
        self.effort = ""

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        return Completion(
            text=json.dumps(self.data),
            data=self.data,
            provider=self.name,
            model=self.model,
            duration_ms=0.0,
        )
