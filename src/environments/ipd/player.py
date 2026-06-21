from typing import Protocol


class Player(Protocol):
    name: str

    async def move(self, mine: list[str], theirs: list[str]) -> str: ...
