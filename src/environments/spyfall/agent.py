from dataclasses import dataclass, field

from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


@dataclass
class Agent:
    id: str
    provider: Provider
    private: str
    calls: list[Completion] = field(default_factory=list)

    async def say(self, public: str, instruction: str, phase: str, schema: dict = {}) -> Completion:
        messages = [
            Message("system", self.private),
            Message("user", f"{public}\n\n{instruction}" if public else instruction),
        ]
        completion = await self.provider.complete(
            messages, metadata={"agent": self.id, "phase": phase}, schema=schema
        )
        self.calls.append(completion)
        return completion
