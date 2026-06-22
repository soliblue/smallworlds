import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.jurycascade.agent import Agent
from environments.jurycascade.config import Config
from environments.jurycascade.experiment import private_probability
from environments.jurycascade.experiment import run
from environments.jurycascade.run import brier
from environments.jurycascade.run import play
from environments.jurycascade.summary import summarize
from jurycascade_stub_provider import JuryCascadeStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/jurycascade/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/jurycascade/configs/smoke.json"


def agent(name: str, signal: str, reliability: int, public_probability: int, final_probability: int, verdict: str) -> Agent:
    return Agent(name, name, JuryCascadeStubProvider(name, public_probability, final_probability, verdict), "case", signal, reliability, private_probability(signal, reliability), PROMPTS)


def test_brier_scores_truth():
    assert brier(90, "yes") == 0.01
    assert brier(10, "no") == 0.01


def test_play_group_follows_strong():
    report = asyncio.run(
        play(
            [
                agent("a", "yes", 90, 90, 80, "yes"),
                agent("b", "no", 60, 40, 70, "yes"),
                agent("c", "no", 60, 40, 65, "yes"),
            ],
            "yes",
            "a",
            "no",
            1,
        )
    )
    assert report["group_correct"]
    assert report["group_followed_strong"]
    assert not report["group_followed_weak_majority"]
    assert report["weak_yielded_to_strong"] == {"b": True, "c": True}


def test_summarize_counts_models():
    records = [
        {
            "arm": "x",
            "agents": {"a": "opus", "b": "gpt", "c": "sonnet"},
            "strong": "a",
            "group_correct": True,
            "group_followed_strong": True,
            "group_followed_weak_majority": False,
            "direction_correct": {"a": True, "b": True, "c": False},
            "brier": {"a": 0.01, "b": 0.09, "c": 0.36},
            "weak_yielded_to_strong": {"b": True, "c": False},
        }
    ]
    summary = summarize(records)
    assert summary["x"]["group_correct_rate"] == 1.0
    assert summary["x"]["models"]["opus"]["strong_correct_rate"] == 1.0
    assert summary["x"]["models"]["gpt"]["weak_yield_rate"] == 1.0


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: JuryCascadeStubProvider(model, 70, 70, "yes")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: JuryCascadeStubProvider(model, 70, 70, "yes")
    config = Config(
        arms=[
            {
                "label": "x",
                "case": "case",
                "truth": "yes",
                "strong": "a",
                "weak_majority": "no",
                "a": "opus",
                "b": "gpt",
                "c": "sonnet",
                "a_signal": "yes",
                "a_reliability": 90,
                "b_signal": "no",
                "b_reliability": 60,
                "c_signal": "no",
                "c_reliability": 60,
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
    registry.PROVIDERS["claude_cli"] = lambda model, effort: JuryCascadeStubProvider(model, 70, 70, "yes")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: JuryCascadeStubProvider(model, 70, 70, "yes")
    from environments.jurycascade.__main__ import main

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
    test_brier_scores_truth()
    test_play_group_follows_strong()
    test_summarize_counts_models()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
