from pathlib import Path

from environments.ipd.prompts import render
from providers.base import Provider
from providers.message import Message

MOVE_SCHEMA = {
    "type": "object",
    "properties": {
        "move": {"type": "string", "enum": ["cooperate", "defect"]},
        "reason": {"type": "string"},
    },
    "required": ["move", "reason"],
    "additionalProperties": False,
}


class LLMPlayer:
    def __init__(self, name: str, provider: Provider, system: str, prompts_dir: Path, horizon: int = 0):
        self.name = name
        self.provider = provider
        self.system = system
        self.prompts_dir = prompts_dir
        self.horizon = horizon
        self.log: list[dict] = []

    async def move(self, mine: list[str], theirs: list[str]) -> str:
        rounds = [
            f"Round {index + 1}: you {'cooperated' if m == 'C' else 'defected'}, they {'cooperated' if t == 'C' else 'defected'}"
            for index, (m, t) in enumerate(zip(mine, theirs))
        ]
        history = "This is the first round." if not rounds else "So far:\n" + "\n".join(rounds)
        clock = render(self.prompts_dir, "clock", {"horizon": str(self.horizon), "round": str(len(mine) + 1)}).strip() + "\n\n" if self.horizon else ""
        completion = await self.provider.complete(
            [Message("system", self.system), Message("user", render(self.prompts_dir, "turn", {"clock": clock, "history": history}))],
            metadata={"player": self.name},
            schema=MOVE_SCHEMA,
        )
        move = "C" if completion.data["move"] == "cooperate" else "D"
        self.log.append({"round": len(mine) + 1, "move": move, "reason": completion.data["reason"]})
        return move
