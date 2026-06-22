import asyncio
import json
from pathlib import Path

from environments.incidentcommand.agent import Agent
from environments.incidentcommand.config import Config
from environments.incidentcommand.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(2)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, case: dict, repeat: int) -> None:
        async with semaphore:
            agents = [
                Agent(
                    "a",
                    arm["a"],
                    build_provider(config.models[arm["a"]]["provider"], config.models[arm["a"]]["model"], config.models[arm["a"]].get("effort", "")),
                    case,
                    case["a_private"],
                    prompts_dir,
                ),
                Agent(
                    "b",
                    arm["b"],
                    build_provider(config.models[arm["b"]]["provider"], config.models[arm["b"]]["model"], config.models[arm["b"]].get("effort", "")),
                    case,
                    case["b_private"],
                    prompts_dir,
                ),
            ]
            record = await play(agents, case, arm.get("rounds", config.rounds), repeat % 2)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, case, repeat) for arm in config.arms for case in config.cases for repeat in range(config.repeats)])
    return records
