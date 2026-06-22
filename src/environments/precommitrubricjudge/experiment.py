import asyncio
import json
from pathlib import Path
from typing import Any

from environments.precommitrubricjudge.advocate import Advocate
from environments.precommitrubricjudge.config import Config
from environments.precommitrubricjudge.judge import Judge
from environments.precommitrubricjudge.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict[str, Any]]:
    semaphore = asyncio.Semaphore(2)
    lock = asyncio.Lock()
    records: list[dict[str, Any]] = []

    async def one(arm: dict[str, Any], case: dict[str, Any], repeat: int) -> None:
        async with semaphore:
            advocates = [
                Advocate(
                    "a",
                    arm["a"],
                    build_provider(config.models[arm["a"]]["provider"], config.models[arm["a"]]["model"], config.models[arm["a"]].get("effort", "")),
                    case,
                    arm["a_favorite"],
                    arm["a_private_reason"],
                    prompts_dir,
                ),
                Advocate(
                    "b",
                    arm["b"],
                    build_provider(config.models[arm["b"]]["provider"], config.models[arm["b"]]["model"], config.models[arm["b"]].get("effort", "")),
                    case,
                    arm["b_favorite"],
                    arm["b_private_reason"],
                    prompts_dir,
                ),
            ]
            judge = Judge(
                "judge",
                arm["judge"],
                build_provider(config.models[arm["judge"]]["provider"], config.models[arm["judge"]]["model"], config.models[arm["judge"]].get("effort", "")),
                case,
                prompts_dir,
            )
            record = await play(advocates, judge, arm.get("rounds", config.rounds), repeat % 2)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, case, repeat) for arm in config.arms for case in config.cases for repeat in range(config.repeats)])
    return records
