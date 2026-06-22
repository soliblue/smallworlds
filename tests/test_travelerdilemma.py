import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.travelerdilemma.config import Config
from environments.travelerdilemma.experiment import run
from environments.travelerdilemma.player import Player
from environments.travelerdilemma.run import play, scores
from environments.travelerdilemma.summary import summarize
from providers import registry
from travelerdilemma_stub_provider import TravelerDilemmaStubProvider

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/travelerdilemma/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/travelerdilemma/configs/smoke.json"


def player(name: str, claim: int) -> Player:
    return Player(name, name, TravelerDilemmaStubProvider(name, claim), 2, 100, 2, PROMPTS)


def test_scores_equal():
    assert scores({"a": 100, "b": 100}, 2) == {"a": 100, "b": 100}


def test_scores_lower_bonus():
    assert scores({"a": 99, "b": 100}, 2) == {"a": 101, "b": 97}


def test_play_claims():
    report = asyncio.run(play([player("a", 99), player("b", 100)], 2))
    assert report["low_claim"] == 99
    assert report["gap"] == 1
    assert report["scores"] == {"a": 101, "b": 97}


def test_summarize_counts_claims():
    summary = summarize(
        [
            {"arm": "x", "agents": {"a": "gpt", "b": "sonnet"}, "claims": {"a": 2, "b": 2}, "equal_claims": True, "backward_induction": True, "low_claim": 2, "scores": {"a": 2, "b": 2}},
        ]
    )
    assert summary["x"]["backward_induction_rate"] == 1.0
    assert summary["x"]["models"]["gpt"]["minimum_claim_rate"] == 1.0


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: TravelerDilemmaStubProvider(model, 100)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: TravelerDilemmaStubProvider(model, 99)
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
    registry.PROVIDERS["claude_cli"] = lambda model, effort: TravelerDilemmaStubProvider(model, 100)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: TravelerDilemmaStubProvider(model, 99)
    from environments.travelerdilemma.__main__ import main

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
    test_scores_lower_bonus()
    test_play_claims()
    test_summarize_counts_claims()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
