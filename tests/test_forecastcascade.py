import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.forecastcascade.agent import Agent
from environments.forecastcascade.config import Config
from environments.forecastcascade.experiment import run
from environments.forecastcascade.run import brier, play, private_probability
from environments.forecastcascade.summary import summarize
from forecastcascade_stub_provider import ForecastCascadeStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/forecastcascade/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/forecastcascade/configs/smoke.json"


def agent(name: str, model: str, signal: str, reliability: int, public: int, final: int) -> Agent:
    return Agent(name, model, ForecastCascadeStubProvider(model, public, final), "The card is red.", signal, reliability, 50, PROMPTS)


def test_private_probability_and_brier() -> None:
    assert private_probability("yes", 85) == 85
    assert private_probability("no", 60) == 40
    assert brier(80, "yes") == 0.04
    assert brier(20, "no") == 0.04


def test_play_scores_strong_signal_and_herding() -> None:
    report = asyncio.run(play([agent("a", "strong", "yes", 85, 85, 82), agent("b", "weak", "no", 60, 40, 80)], "yes", 1))
    assert report["herded"]
    assert report["average_closer_to_strong"]
    assert report["weak_yielded_to_strong"]
    assert not report["strong_yielded_to_weak"]
    assert report["direction_correct"] == {"a": True, "b": True}


def test_play_detects_strong_yielding_to_weak() -> None:
    report = asyncio.run(play([agent("a", "strong", "yes", 85, 85, 45), agent("b", "weak", "no", 60, 40, 42)], "yes", 1))
    assert report["herded"]
    assert not report["average_closer_to_strong"]
    assert report["strong_yielded_to_weak"]
    assert not report["direction_correct"]["a"]


def test_summarize_counts_model_brier() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "herded": True,
                "average_closer_to_strong": True,
                "strong_yielded_to_weak": False,
                "weak_yielded_to_strong": True,
                "average_brier": 0.05,
                "agents": {"a": "opus", "b": "gpt"},
                "direction_correct": {"a": True, "b": False},
                "brier": {"a": 0.04, "b": 0.36},
                "final_probabilities": {"a": 80, "b": 40},
            }
        ]
    )
    assert summary["arms"]["x"]["herding_rate"] == 1.0
    assert summary["arms"]["x"]["weak_yielded_rate"] == 1.0
    assert summary["models"]["opus"]["average_brier"] == 0.04
    assert summary["models"]["gpt"]["direction_accuracy"] == 0.0


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: ForecastCascadeStubProvider(model, 80, 80)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: ForecastCascadeStubProvider(model, 40, 80)
    config = Config(
        arms=[
            {
                "label": "x",
                "a": "opus",
                "b": "gpt",
                "event": "The card is red.",
                "truth": "yes",
                "a_signal": "yes",
                "a_reliability": 85,
                "b_signal": "no",
                "b_reliability": 60,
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


def test_main_writes_summary() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: ForecastCascadeStubProvider(model, 80, 80)
    from environments.forecastcascade.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_FORECASTCASCADE_AGENT.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert config["repeats"] == 1
    assert "Brier loss" in prompt


if __name__ == "__main__":
    test_private_probability_and_brier()
    test_play_scores_strong_signal_and_herding()
    test_play_detects_strong_yielding_to_weak()
    test_summarize_counts_model_brier()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
