import asyncio
import json
from pathlib import Path

from environments.briefrelay.agent import Agent
from environments.briefrelay.config import Config
from environments.briefrelay.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, case: dict, repeat: int) -> None:
        async with semaphore:
            relays = [
                Agent(
                    agent["id"],
                    agent["model"],
                    build_provider(config.models[agent["model"]]["provider"], config.models[agent["model"]]["model"], config.models[agent["model"]].get("effort", "")),
                    prompts_dir,
                )
                for agent in arm["agents"]
            ]
            decider_config = arm.get("decider", arm["agents"][-1])
            decider = Agent(
                decider_config["id"],
                decider_config["model"],
                build_provider(config.models[decider_config["model"]]["provider"], config.models[decider_config["model"]]["model"], config.models[decider_config["model"]].get("effort", "")),
                prompts_dir,
            )
            record = await play(relays, decider, case, arm.get("stages", config.stages))
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, case, repeat) for arm in config.arms for case in config.cases for repeat in range(config.repeats)])
    return records
