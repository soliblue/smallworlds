import asyncio
import json
from pathlib import Path

from environments.centipede.config import Config
from environments.centipede.player import Player
from environments.centipede.run import default_nodes, play, table
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            nodes = arm.get("nodes", config.nodes) or default_nodes()
            final_payoffs = arm.get("final_payoffs", config.final_payoffs)
            payoff_table = table(nodes, final_payoffs)
            players = [
                Player(
                    seat,
                    arm[seat],
                    build_provider(config.models[arm[seat]]["provider"], config.models[arm[seat]]["model"], config.models[arm[seat]].get("effort", "")),
                    prompts_dir,
                    payoff_table,
                )
                for seat in ["a", "b"]
            ]
            record = await play(players, nodes, final_payoffs)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
