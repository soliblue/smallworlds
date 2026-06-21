import asyncio
import json
from pathlib import Path

from environments.ipd.match import play_match
from environments.ipd.player import Player


async def run_tournament(players: list[Player], rounds: int, repeats: int, out_path: Path) -> list[dict]:
    pairs = [(players[i], players[j]) for i in range(len(players)) for j in range(i, len(players))]
    semaphore = asyncio.Semaphore(3)
    lock = asyncio.Lock()
    results: list[dict] = []

    async def guarded(a: Player, b: Player) -> None:
        async with semaphore:
            match = await play_match(a, b, rounds)
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(match) + "\n")
            results.append(match)

    await asyncio.gather(*[guarded(a, b) for _ in range(repeats) for a, b in pairs], return_exceptions=True)
    return results
