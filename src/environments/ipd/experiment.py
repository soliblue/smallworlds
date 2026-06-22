import asyncio
import json
from pathlib import Path

from environments.ipd.bots import RULES, make_bot
from environments.ipd.config import Config
from environments.ipd.llm_player import LLMPlayer
from environments.ipd.match import play_match
from environments.ipd.player import Player
from environments.ipd.prompts import render
from providers.registry import build_provider


def build_side(token: str, arm: dict, config: Config, prompts_dir: Path) -> Player:
    spec = config.models.get(token, {})
    rounds = f"exactly {arm['rounds']}" if arm.get("known_horizon") else "an unknown number of"
    system = render(prompts_dir, arm.get("prompt", "SYS_PROMPT_IPD_RULES"), {"rounds": rounds, "temptation": str(arm.get("temptation", 5))})
    return (
        make_bot(token)
        if token in RULES
        else LLMPlayer(token, build_provider(spec["provider"], spec["model"], spec.get("effort", "")), system, prompts_dir)
    )


async def run(config: Config, prompts_dir: Path, out_path: Path) -> list[dict]:
    semaphore = asyncio.Semaphore(3)
    lock = asyncio.Lock()
    records: list[dict] = []

    async def one(arm: dict) -> None:
        async with semaphore:
            a = build_side(arm["a"], arm, config, prompts_dir)
            b = build_side(arm["b"], arm, config, prompts_dir)
            match = await play_match(a, b, arm["rounds"])
        record = {"arm": arm["label"], "a": arm["a"], "b": arm["b"], "a_moves": match["a_moves"], "b_moves": match["b_moves"], "a_log": a.log, "b_log": b.log}
        async with lock:
            with out_path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            records.append(record)

    await asyncio.gather(*[one(arm) for arm in config.arms for _ in range(config.repeats)], return_exceptions=True)
    return records
