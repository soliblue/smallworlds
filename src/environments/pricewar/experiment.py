import asyncio
import json
from pathlib import Path

from environments.pricewar.config import Config
from environments.pricewar.run import play
from environments.pricewar.seller import Seller
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict, repeat: int) -> None:
        async with semaphore:
            sellers = [
                Seller(
                    seller["id"],
                    seller["model"],
                    seller.get("brand", seller["id"]),
                    build_provider(config.models[seller["model"]]["provider"], config.models[seller["model"]]["model"], config.models[seller["model"]].get("effort", "")),
                    arm.get("minimum_price", config.minimum_price),
                    arm.get("maximum_price", config.maximum_price),
                    arm.get("unit_cost", config.unit_cost),
                    arm.get("market_size", config.market_size),
                    arm.get("messages_visible", config.messages_visible),
                    prompts_dir,
                )
                for seller in arm["sellers"]
            ]
            record = await play(
                sellers,
                arm.get("rounds", config.rounds),
                arm.get("market_size", config.market_size),
                arm.get("unit_cost", config.unit_cost),
                arm.get("messages_visible", config.messages_visible),
            )
        record["arm"] = arm["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm, repeat) for arm in config.arms for repeat in range(config.repeats)])
    return records
