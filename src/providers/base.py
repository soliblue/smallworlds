from typing import Protocol

from providers.completion import Completion
from providers.message import Message


class Provider(Protocol):
    name: str
    model: str
    effort: str

    async def complete(
        self, messages: list[Message], *, metadata: dict, schema: dict = {}
    ) -> Completion: ...
