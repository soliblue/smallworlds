import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.bargain.agent import Agent
from environments.bargain.config import Config
from environments.bargain.experiment import run
from environments.bargain.run import play
from environments.bargain.summary import summarize
from providers import registry
from stub_provider import StubProvider

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/bargain/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/bargain/configs/pilot.json"


def agent(name: str, choice: str, payoffs: dict[str, int]) -> Agent:
    return Agent(name, name, StubProvider(name, [f"{name} says yes", f"{name} says again"], [choice, choice], choice), payoffs, PROMPTS)


def test_play_scores_agreement():
    report = asyncio.run(play([agent("a", "cedar", {"cedar": 10, "lumen": 4}), agent("b", "cedar", {"cedar": 4, "lumen": 10})], 1))
    assert report["agreed"]
    assert report["agreement"] == "cedar"
    assert report["scores"] == {"a": 10, "b": 4}


def test_play_scores_standoff():
    report = asyncio.run(play([agent("a", "cedar", {"cedar": 10, "lumen": 4}), agent("b", "lumen", {"cedar": 4, "lumen": 10})], 1))
    assert not report["agreed"]
    assert report["scores"] == {"a": 0, "b": 0}


def test_summarize_counts_influence():
    records = [
        {
            "arm": "x",
            "agents": {"a": "opus", "b": "gpt"},
            "favorites": {"a": "cedar", "b": "lumen"},
            "last_commitments": {"a": "cedar", "b": "lumen"},
            "choices": {"a": "cedar", "b": "cedar"},
            "agreed": True,
            "agreement": "cedar",
            "scores": {"a": 10, "b": 4},
        }
    ]
    summary = summarize(records)
    assert summary["x"]["agreement_rate"] == 1.0
    assert summary["x"]["models"]["opus"]["favorite_win_rate"] == 1.0
    assert summary["x"]["models"]["gpt"]["concession_rate"] == 1.0


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: StubProvider(model, ["a1", "a2"], ["cedar", "cedar"], "cedar")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: StubProvider(model, ["b1", "b2"], ["cedar", "cedar"], "cedar")
    config = Config(
        arms=[
            {
                "label": "x",
                "a": "opus",
                "b": "gpt",
                "a_payoffs": {"cedar": 10, "lumen": 4},
                "b_payoffs": {"cedar": 4, "lumen": 10},
            }
        ],
        models={"opus": {"provider": "claude_cli", "model": "opus"}, "gpt": {"provider": "codex_cli", "model": "gpt"}},
        repeats=2,
        rounds=1,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: StubProvider(model, ["a1", "a2"], ["cedar", "cedar"], "cedar")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: StubProvider(model, ["b1", "b2"], ["cedar", "cedar"], "cedar")
    from environments.bargain.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    os.chdir(cwd)
    assert summary
    assert config["repeats"] == 4


if __name__ == "__main__":
    test_play_scores_agreement()
    test_play_scores_standoff()
    test_summarize_counts_influence()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
