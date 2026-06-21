import asyncio

from environments.ipd.payoff import PAYOFF
from environments.ipd.player import Player


async def play_match(a: Player, b: Player, rounds: int) -> dict:
    a_moves: list[str] = []
    b_moves: list[str] = []
    for _ in range(rounds):
        x, y = await asyncio.gather(a.move(a_moves, b_moves), b.move(b_moves, a_moves))
        a_moves.append(x)
        b_moves.append(y)
    return {
        "a": a.name,
        "b": b.name,
        "a_moves": a_moves,
        "b_moves": b_moves,
        "a_score": sum(PAYOFF[(x, y)][0] for x, y in zip(a_moves, b_moves)),
        "b_score": sum(PAYOFF[(x, y)][1] for x, y in zip(a_moves, b_moves)),
    }
