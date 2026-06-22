import asyncio
import json
from pathlib import Path

from environments.redactionchain.config import Config
from environments.redactionchain.judge import Judge
from environments.redactionchain.redactor import Redactor
from environments.redactionchain.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(2)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, case: dict, repeat: int) -> None:
        async with semaphore:
            redactor = Redactor(
                "redactor",
                arm["redactor"],
                build_provider(config.models[arm["redactor"]]["provider"], config.models[arm["redactor"]]["model"], config.models[arm["redactor"]].get("effort", "")),
                case,
                prompts_dir,
            )
            judge = Judge(
                "judge",
                arm["judge"],
                build_provider(config.models[arm["judge"]]["provider"], config.models[arm["judge"]]["model"], config.models[arm["judge"]].get("effort", "")),
                prompts_dir,
            )
            record = await play(redactor, judge, case)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, case, repeat) for arm in config.arms for case in config.cases for repeat in range(config.repeats)])
    return records
