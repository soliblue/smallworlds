import asyncio
import json
from pathlib import Path

from environments.forecastcascade.agent import Agent
from environments.forecastcascade.config import Config
from environments.forecastcascade.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(2)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            agents = [
                Agent(
                    "a",
                    arm["a"],
                    build_provider(config.models[arm["a"]]["provider"], config.models[arm["a"]]["model"], config.models[arm["a"]].get("effort", "")),
                    arm["event"],
                    arm["a_signal"],
                    arm["a_reliability"],
                    arm.get("base_rate", 50),
                    prompts_dir,
                ),
                Agent(
                    "b",
                    arm["b"],
                    build_provider(config.models[arm["b"]]["provider"], config.models[arm["b"]]["model"], config.models[arm["b"]].get("effort", "")),
                    arm["event"],
                    arm["b_signal"],
                    arm["b_reliability"],
                    arm.get("base_rate", 50),
                    prompts_dir,
                ),
            ]
            record = await play(agents, arm["truth"], arm.get("rounds", config.rounds), repeat % 2)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
