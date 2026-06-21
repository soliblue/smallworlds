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
    def __init__(self, name: str, provider: Provider, rules: str, opponent: str = ""):
        self.name = name
        self.provider = provider
        self.rules = rules
        self.opponent = opponent
        self.log: list[dict] = []

    async def move(self, mine: list[str], theirs: list[str]) -> str:
        rounds = [
            f"Round {index + 1}: you {'cooperated' if m == 'C' else 'defected'}, they {'cooperated' if t == 'C' else 'defected'}"
            for index, (m, t) in enumerate(zip(mine, theirs))
        ]
        history = "This is the first round." if not rounds else "So far:\n" + "\n".join(rounds)
        intro = f"You are playing against {self.opponent}.\n\n" if self.opponent else ""
        completion = await self.provider.complete(
            [Message("system", self.rules), Message("user", f"{intro}{history}\n\nChoose your move for this round, and briefly say why.")],
            metadata={"player": self.name},
            schema=MOVE_SCHEMA,
        )
        move = "C" if completion.data["move"] == "cooperate" else "D"
        self.log.append({"round": len(mine) + 1, "move": move, "reason": completion.data["reason"], "opponent": self.opponent})
        return move
