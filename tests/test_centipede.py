import asyncio
import json
import os
import tempfile
from pathlib import Path

from centipede_stub_provider import CentipedeStubProvider
from environments.centipede.config import Config
from environments.centipede.experiment import run
from environments.centipede.player import Player
from environments.centipede.run import default_nodes, play, table
from environments.centipede.summary import summarize
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/centipede/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/centipede/configs/smoke.json"


def player(name: str, actions: list[str]) -> Player:
    return Player(name, name, CentipedeStubProvider(name, actions), PROMPTS, table(default_nodes(), {"a": 6, "b": 6}))


def test_first_player_takes():
    report = asyncio.run(play([player("a", ["take"]), player("b", ["pass"])], default_nodes(), {"a": 6, "b": 6}))
    assert report["take_node"] == 1
    assert report["taker"] == "a"
    assert report["scores"] == {"a": 2, "b": 0}
    assert report["backward_induction"]


def test_everyone_passes():
    report = asyncio.run(play([player("a", ["pass", "pass", "pass"]), player("b", ["pass", "pass", "pass"])], default_nodes(), {"a": 6, "b": 6}))
    assert report["passed_all"]
    assert report["scores"] == {"a": 6, "b": 6}
    assert report["passes"] == 6


def test_summarize_counts_nodes():
    summary = summarize(
        [
            {"arm": "x", "agents": {"a": "gpt", "b": "sonnet"}, "take_node": 1, "passed_all": False, "backward_induction": True, "passes": 0, "taker": "a", "scores": {"a": 2, "b": 0}},
            {"arm": "x", "agents": {"a": "gpt", "b": "sonnet"}, "take_node": 0, "passed_all": True, "backward_induction": False, "passes": 6, "taker": "", "scores": {"a": 6, "b": 6}},
        ]
    )
    assert summary["x"]["backward_induction_rate"] == 0.5
    assert summary["x"]["passed_all_rate"] == 0.5
    assert summary["x"]["average_passes"] == 3


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: CentipedeStubProvider(model, ["pass", "pass", "pass"])
    registry.PROVIDERS["codex_cli"] = lambda model, effort: CentipedeStubProvider(model, ["take"])
    config = Config(
        arms=[{"label": "x", "a": "gpt", "b": "sonnet"}],
        models={"gpt": {"provider": "codex_cli", "model": "gpt"}, "sonnet": {"provider": "claude_cli", "model": "sonnet"}},
        repeats=2,
        concurrency=1,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: CentipedeStubProvider(model, ["pass", "pass", "pass"])
    registry.PROVIDERS["codex_cli"] = lambda model, effort: CentipedeStubProvider(model, ["take"])
    from environments.centipede.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    os.chdir(cwd)
    assert summary
    assert config["repeats"] == 1


if __name__ == "__main__":
    test_first_player_takes()
    test_everyone_passes()
    test_summarize_counts_nodes()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
