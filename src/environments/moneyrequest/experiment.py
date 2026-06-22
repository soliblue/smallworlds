import asyncio
import json
from pathlib import Path

from environments.moneyrequest.config import Config
from environments.moneyrequest.player import Player
from environments.moneyrequest.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            players = [
                Player(
                    seat,
                    arm[seat],
                    build_provider(config.models[arm[seat]]["provider"], config.models[arm[seat]]["model"], config.models[arm[seat]].get("effort", "")),
                    arm.get("minimum", config.minimum),
                    arm.get("maximum", config.maximum),
                    arm.get("bonus", config.bonus),
                    arm.get("penalty", config.penalty),
                    prompts_dir,
                )
                for seat in ["a", "b"]
            ]
            record = await play(players, arm.get("bonus", config.bonus), arm.get("penalty", config.penalty))
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
