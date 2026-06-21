import asyncio
import json
import shutil
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from environments.spyfall.config import Config
from environments.spyfall.experiment import run_experiment
from environments.spyfall.summary import summarize


async def main(config_path: str) -> Path:
    config = Config(**json.loads(Path(config_path).read_text()))
    prompts_dir = Path(__file__).parent / "prompts"
    reports = await run_experiment(config, prompts_dir)
    summary = summarize(reports)
    run_dir = Path("runs") / f"spyfall-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}"
    games_dir = run_dir / "games"
    games_dir.mkdir(parents=True)
    shutil.copytree(prompts_dir, run_dir / "prompts")
    (run_dir / "config.json").write_text(json.dumps(asdict(config), indent=2))
    (run_dir / "summary.json").write_text(json.dumps(asdict(summary), indent=2))
    for index, report in enumerate(reports):
        (games_dir / f"game-{index}.json").write_text(json.dumps(asdict(report), indent=2))
    return run_dir


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
