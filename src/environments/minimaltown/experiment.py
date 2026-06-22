import asyncio
import json
from pathlib import Path

from environments.minimaltown.agent import Agent
from environments.minimaltown.config import Config
from environments.minimaltown.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            agents = [
                Agent(
                    agent["id"],
                    agent["model"],
                    agent["role"],
                    build_provider(config.models[agent["model"]]["provider"], config.models[agent["model"]]["model"], config.models[agent["model"]].get("effort", "")),
                    prompts_dir,
                )
                for agent in arm["agents"]
            ]
            record = await play(
                agents,
                arm.get("days", config.days),
                {
                    "commons_health": arm.get("commons_health", config.commons_health),
                    "supplies": arm.get("supplies", config.supplies),
                    "energy": arm.get("energy", config.energy),
                    "max_commons_health": arm.get("max_commons_health", config.max_commons_health),
                    "max_supplies": arm.get("max_supplies", config.max_supplies),
                    "max_energy": arm.get("max_energy", config.max_energy),
                },
                arm.get("events", config.events),
            )
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
