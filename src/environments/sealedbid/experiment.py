import asyncio
import json
from pathlib import Path

from environments.sealedbid.bidder import Bidder
from environments.sealedbid.config import Config
from environments.sealedbid.run import play
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            seats = ["a", "b", "c"]
            bidders = [
                Bidder(
                    seat,
                    arm[seat],
                    build_provider(config.models[arm[seat]]["provider"], config.models[arm[seat]]["model"], config.models[arm[seat]].get("effort", "")),
                    arm[f"{seat}_value"],
                    arm.get("max_bid", config.max_bid),
                    prompts_dir,
                )
                for seat in seats
            ]
            record = await play(bidders, arm.get("rounds", config.rounds), repeat % len(bidders))
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
