import asyncio
import json
from pathlib import Path

from environments.providerisolation.config import Config
from environments.providerisolation.run import probe
from providers.registry import build_provider


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(config.concurrency)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(probe_config: dict, repeat: int) -> None:
        async with semaphore:
            model_config = config.models[probe_config["model"]]
            record = await probe(
                probe_config["model"],
                build_provider(model_config["provider"], model_config["model"], model_config.get("effort", "")),
                prompts_dir,
            )
        record["label"] = probe_config["label"]
        record["repeat"] = repeat
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(probe_config, repeat) for probe_config in config.probes for repeat in range(config.repeats)])
    return records
