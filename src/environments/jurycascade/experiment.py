import asyncio
import json
from pathlib import Path

from environments.jurycascade.agent import Agent
from environments.jurycascade.config import Config
from environments.jurycascade.run import play
from providers.registry import build_provider


def private_probability(signal: str, reliability: int) -> int:
    return reliability if signal == "yes" else 100 - reliability


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            seats = ["a", "b", "c"]
            agents = [
                Agent(
                    seat,
                    arm[seat],
                    build_provider(config.models[arm[seat]]["provider"], config.models[arm[seat]]["model"], config.models[arm[seat]].get("effort", "")),
                    arm["case"],
                    arm[f"{seat}_signal"],
                    arm[f"{seat}_reliability"],
                    private_probability(arm[f"{seat}_signal"], arm[f"{seat}_reliability"]),
                    prompts_dir,
                )
                for seat in seats
            ]
            record = await play(agents, arm["truth"], arm["strong"], arm["weak_majority"], arm.get("rounds", config.rounds), repeat % len(agents))
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
