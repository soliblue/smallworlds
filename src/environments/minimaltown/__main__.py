import asyncio
import json
import shutil
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from environments.minimaltown.config import Config
from environments.minimaltown.experiment import run
from environments.minimaltown.summary import markdown_report, summarize


async def main(config_path: str) -> Path:
    config = Config(**json.loads(Path(config_path).read_text()))
    prompts_dir = Path(__file__).parent / "prompts"
    run_dir = Path("runs") / ("minimaltown-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    run_dir.mkdir(parents=True)
    shutil.copytree(prompts_dir, run_dir / "prompts")
    (run_dir / "config.json").write_text(json.dumps(asdict(config), indent=2))
    records = await run(config, prompts_dir, run_dir / "trials.jsonl")
    summary = summarize(records)
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    (run_dir / "report.md").write_text(markdown_report(summary))
    return run_dir


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
