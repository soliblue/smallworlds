from typing import Callable


class Bot:
    def __init__(self, name: str, rule: Callable[[list[str], list[str]], str]):
        self.name = name
        self.rule = rule

    async def move(self, mine: list[str], theirs: list[str]) -> str:
        return self.rule(mine, theirs)
