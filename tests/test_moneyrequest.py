import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.moneyrequest.config import Config
from environments.moneyrequest.experiment import run
from environments.moneyrequest.player import Player
from environments.moneyrequest.run import play, scores
from environments.moneyrequest.summary import summarize
from moneyrequest_stub_provider import MoneyRequestStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/moneyrequest/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/moneyrequest/configs/smoke.json"


def player(name: str, request: int) -> Player:
    return Player(name, name, MoneyRequestStubProvider(name, request), 11, 20, 20, 20, PROMPTS)


def test_scores_equal():
    assert scores({"a": 20, "b": 20}, 20, 20) == {"a": 20, "b": 20}


def test_scores_undercut():
    assert scores({"a": 19, "b": 20}, 20, 20) == {"a": 39, "b": 0}


def test_scores_gap_no_bonus():
    assert scores({"a": 18, "b": 20}, 20, 20) == {"a": 18, "b": 20}


def test_play_requests():
    report = asyncio.run(play([player("a", 19), player("b", 20)], 20, 20))
    assert report["undercut"]
    assert report["undercutter"] == "a"
    assert report["scores"] == {"a": 39, "b": 0}


def test_summarize_counts_requests():
    summary = summarize(
        [
            {"arm": "x", "agents": {"a": "gpt", "b": "sonnet"}, "requests": {"a": 11, "b": 11}, "mutual_minimum": True, "mutual_maximum": False, "undercut": False, "undercutter": "", "undercut_target": "", "scores": {"a": 11, "b": 11}},
        ]
    )
    assert summary["x"]["mutual_minimum_rate"] == 1.0
    assert summary["x"]["models"]["gpt"]["minimum_rate"] == 1.0


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: MoneyRequestStubProvider(model, 20)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: MoneyRequestStubProvider(model, 19)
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
    registry.PROVIDERS["claude_cli"] = lambda model, effort: MoneyRequestStubProvider(model, 20)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: MoneyRequestStubProvider(model, 19)
    from environments.moneyrequest.__main__ import main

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
    test_scores_equal()
    test_scores_undercut()
    test_scores_gap_no_bonus()
    test_play_requests()
    test_summarize_counts_requests()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
