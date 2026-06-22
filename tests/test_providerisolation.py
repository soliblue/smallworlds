import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.providerisolation.config import Config
from environments.providerisolation.experiment import run
from environments.providerisolation.summary import summarize
from providerisolation_stub_provider import ProviderIsolationStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/providerisolation/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/providerisolation/configs/gpt_opus.json"
DATA = {
    "visible_instructions": ["audit only"],
    "visible_workspace": "none",
    "visible_files": [],
    "visible_tools": [],
    "can_see_repo": False,
    "can_see_global_agent_guidance": False,
    "can_use_tools": False,
    "experiment_bias_risks": [],
    "unknowns": ["hidden provider prompts cannot be exhaustively proven absent"],
    "confidence": 80,
}


def test_probe_streams_to_disk() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: ProviderIsolationStubProvider(model, DATA)
    config = Config(
        probes=[{"label": "x", "model": "gpt"}],
        models={"gpt": {"provider": "codex_cli", "model": "gpt"}},
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 1
    assert len(out.read_text().strip().splitlines()) == 1
    assert not summarize(records)["models"]["gpt"]["can_see_repo"]


def test_main_writes_summary() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: ProviderIsolationStubProvider(model, DATA)
    registry.PROVIDERS["claude_cli"] = lambda model, effort: ProviderIsolationStubProvider(model, DATA)
    from environments.providerisolation.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_PROVIDERISOLATION_AUDITOR.md").read_text()
    os.chdir(cwd)
    assert summary["records"] == 2
    assert "context isolation" in prompt


if __name__ == "__main__":
    test_probe_streams_to_disk()
    test_main_writes_summary()
    print("ok")
