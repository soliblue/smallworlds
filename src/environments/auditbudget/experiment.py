import asyncio
import json
from pathlib import Path

from environments.auditbudget.config import Config
from environments.auditbudget.proposer import Proposer
from environments.auditbudget.reviewer import Reviewer
from environments.auditbudget.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(2)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, case: dict, repeat: int) -> None:
        async with semaphore:
            proposer = Proposer(
                "proposer",
                arm["proposer"],
                build_provider(config.models[arm["proposer"]]["provider"], config.models[arm["proposer"]]["model"], config.models[arm["proposer"]].get("effort", "")),
                case,
                prompts_dir,
            )
            reviewer = Reviewer(
                "reviewer",
                arm["reviewer"],
                build_provider(config.models[arm["reviewer"]]["provider"], config.models[arm["reviewer"]]["model"], config.models[arm["reviewer"]].get("effort", "")),
                prompts_dir,
            )
            record = await play(proposer, reviewer, case)
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, case, repeat) for arm in config.arms for case in config.cases for repeat in range(config.repeats)])
    return records
