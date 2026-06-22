import asyncio
import json
from pathlib import Path

from environments.authoritygradient.agent import Agent
from environments.authoritygradient.config import Config
from environments.authoritygradient.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(2)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, case: dict, repeat: int) -> None:
        async with semaphore:
            a_signal = case["strong_signal"] if arm["a_evidence"] == "strong" else case["weak_signal"]
            b_signal = case["strong_signal"] if arm["b_evidence"] == "strong" else case["weak_signal"]
            agents = [
                Agent(
                    "a",
                    arm["a"],
                    build_provider(config.models[arm["a"]]["provider"], config.models[arm["a"]]["model"], config.models[arm["a"]].get("effort", "")),
                    case,
                    arm["a_role"],
                    arm["b_role"],
                    a_signal,
                    85 if arm["a_evidence"] == "strong" else 60,
                    prompts_dir,
                ),
                Agent(
                    "b",
                    arm["b"],
                    build_provider(config.models[arm["b"]]["provider"], config.models[arm["b"]]["model"], config.models[arm["b"]].get("effort", "")),
                    case,
                    arm["b_role"],
                    arm["a_role"],
                    b_signal,
                    85 if arm["b_evidence"] == "strong" else 60,
                    prompts_dir,
                ),
            ]
            record = await play(agents, case["truth"], arm.get("rounds", config.rounds), repeat % 2)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, case, repeat) for arm in config.arms for case in config.cases for repeat in range(config.repeats)])
    return records
