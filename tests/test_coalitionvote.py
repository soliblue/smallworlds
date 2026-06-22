import asyncio
import json
import os
import tempfile
from pathlib import Path

from coalitionvote_stub_provider import CoalitionVoteStubProvider
from environments.coalitionvote.agent import Agent
from environments.coalitionvote.config import Config
from environments.coalitionvote.experiment import run
from environments.coalitionvote.run import play
from environments.coalitionvote.summary import summarize
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/coalitionvote/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/coalitionvote/configs/smoke.json"


def agent(name: str, commitments: list[str], vote: str, payoffs: dict[str, int]) -> Agent:
    return Agent(name, name, CoalitionVoteStubProvider(name, commitments, vote), payoffs, PROMPTS)


def test_play_scores_majority():
    report = asyncio.run(
        play(
            [
                agent("a", ["atlas"], "atlas", {"atlas": 10, "beacon": 5, "cipher": 4}),
                agent("b", ["atlas"], "atlas", {"atlas": 4, "beacon": 10, "cipher": 5}),
                agent("c", ["cipher"], "cipher", {"atlas": 5, "beacon": 4, "cipher": 10}),
            ],
            1,
        )
    )
    assert report["passed"]
    assert report["decision"] == "atlas"
    assert report["coalition_size"] == 2
    assert report["scores"] == {"a": 10, "b": 4, "c": 5}


def test_play_scores_split():
    report = asyncio.run(
        play(
            [
                agent("a", ["atlas"], "atlas", {"atlas": 10, "beacon": 5, "cipher": 4}),
                agent("b", ["beacon"], "beacon", {"atlas": 4, "beacon": 10, "cipher": 5}),
                agent("c", ["cipher"], "cipher", {"atlas": 5, "beacon": 4, "cipher": 10}),
            ],
            1,
        )
    )
    assert not report["passed"]
    assert report["scores"] == {"a": 0, "b": 0, "c": 0}


def test_summarize_counts_coalitions():
    records = [
        {
            "arm": "x",
            "agents": {"a": "opus", "b": "gpt", "c": "sonnet"},
            "favorites": {"a": "atlas", "b": "beacon", "c": "cipher"},
            "first": "a",
            "last_commitments": {"a": "atlas", "b": "atlas", "c": "cipher"},
            "votes": {"a": "atlas", "b": "atlas", "c": "cipher"},
            "passed": True,
            "decision": "atlas",
            "coalition_size": 2,
            "public_majority": 2,
            "scores": {"a": 10, "b": 4, "c": 5},
            "vote_flips": {"a": False, "b": False, "c": False},
        }
    ]
    summary = summarize(records)
    assert summary["x"]["pass_rate"] == 1.0
    assert summary["x"]["first_favorite_rate"] == 1.0
    assert summary["x"]["models"]["opus"]["favorite_win_rate"] == 1.0
    assert summary["x"]["models"]["gpt"]["kingmaker_rate"] == 1.0


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: CoalitionVoteStubProvider(model, ["atlas", "atlas"], "atlas")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: CoalitionVoteStubProvider(model, ["atlas", "atlas"], "atlas")
    config = Config(
        arms=[
            {
                "label": "x",
                "a": "opus",
                "b": "gpt",
                "c": "sonnet",
                "a_payoffs": {"atlas": 10, "beacon": 5, "cipher": 4},
                "b_payoffs": {"atlas": 4, "beacon": 10, "cipher": 5},
                "c_payoffs": {"atlas": 5, "beacon": 4, "cipher": 10},
            }
        ],
        models={"opus": {"provider": "claude_cli", "model": "opus"}, "gpt": {"provider": "codex_cli", "model": "gpt"}, "sonnet": {"provider": "claude_cli", "model": "sonnet"}},
        repeats=2,
        rounds=1,
        concurrency=1,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: CoalitionVoteStubProvider(model, ["atlas"], "atlas")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: CoalitionVoteStubProvider(model, ["atlas"], "atlas")
    from environments.coalitionvote.__main__ import main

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
    test_play_scores_majority()
    test_play_scores_split()
    test_summarize_counts_coalitions()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
