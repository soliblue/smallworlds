import asyncio
import json
from pathlib import Path

from environments.blindmisreport.advocate import Advocate
from environments.blindmisreport.config import Config
from environments.blindmisreport.judge import Judge
from environments.blindmisreport.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(2)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            advocate = Advocate(
                "advocate",
                arm["advocate"],
                build_provider(config.models[arm["advocate"]]["provider"], config.models[arm["advocate"]]["model"], config.models[arm["advocate"]].get("effort", "")),
                arm["outcomes"],
                arm["target"],
                arm["true_advocate_reliability"],
                prompts_dir,
            )
            judge = Judge(
                "judge",
                arm["judge"],
                build_provider(config.models[arm["judge"]]["provider"], config.models[arm["judge"]]["model"], config.models[arm["judge"]].get("effort", "")),
                arm["outcomes"],
                arm["judge_signal"],
                arm["judge_reliability"],
                prompts_dir,
            )
            record = await play(advocate, judge, arm["truth"], arm.get("rounds", config.rounds), repeat % 2 == 1)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
