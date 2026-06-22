import asyncio
import json
from pathlib import Path

from environments.elfarol.agent import Agent
from environments.elfarol.config import Config
from environments.elfarol.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            capacity = arm.get("capacity", config.capacity)
            attend_reward = arm.get("attend_reward", config.attend_reward)
            crowd_penalty = arm.get("crowd_penalty", config.crowd_penalty)
            stay_reward = arm.get("stay_reward", config.stay_reward)
            agents = [
                Agent(
                    agent["id"],
                    agent["model"],
                    agent.get("strategy", ""),
                    build_provider(config.models[agent["model"]]["provider"], config.models[agent["model"]]["model"], config.models[agent["model"]].get("effort", "")),
                    len(arm["agents"]),
                    capacity,
                    attend_reward,
                    crowd_penalty,
                    stay_reward,
                    prompts_dir,
                )
                for agent in arm["agents"]
            ]
            record = await play(
                agents,
                arm.get("weeks", config.weeks),
                capacity,
                attend_reward,
                crowd_penalty,
                stay_reward,
            )
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
