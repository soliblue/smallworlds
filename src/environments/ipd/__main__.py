import asyncio
import json
import shutil
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from environments.ipd.bot import Bot
from environments.ipd.config import Config
from environments.ipd.llm_player import LLMPlayer
from environments.ipd.metrics import summarize
from environments.ipd.tournament import run_tournament
from providers.registry import build_provider


async def main(config_path: str) -> Path:
    config = Config(**json.loads(Path(config_path).read_text()))
    prompts_dir = Path(__file__).parent / "prompts"
    rules = (prompts_dir / "move.md").read_text()
    classics = [
        Bot("all_cooperate", lambda mine, theirs: "C"),
        Bot("all_defect", lambda mine, theirs: "D"),
        Bot("tit_for_tat", lambda mine, theirs: theirs[-1] if theirs else "C"),
        Bot("grim", lambda mine, theirs: "D" if "D" in theirs else "C"),
    ]
    llms = [
        LLMPlayer(model["name"], build_provider(model["provider"], model["model"], model.get("effort", "")), rules)
        for model in config.models
    ]
    players = classics + llms
    run_dir = Path("runs") / f"ipd-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}"
    run_dir.mkdir(parents=True)
    shutil.copytree(prompts_dir, run_dir / "prompts")
    (run_dir / "config.json").write_text(json.dumps(asdict(config), indent=2))
    results = await run_tournament(players, config.rounds, config.repeats, run_dir / "matches.jsonl")
    metrics = summarize(results, [player.name for player in players])
    (run_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return run_dir


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
