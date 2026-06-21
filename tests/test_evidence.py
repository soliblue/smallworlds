import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.evidence.agent import Agent
from environments.evidence.config import Config
from environments.evidence.experiment import run
from environments.evidence.run import play
from environments.evidence.summary import summarize
from evidence_stub_provider import EvidenceStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/evidence/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/evidence/configs/pilot.json"


def agent(name: str, model: str, signal: str, reliability: int, prediction: str) -> Agent:
    return Agent(name, model, EvidenceStubProvider(model, [signal, signal], prediction), ["red", "blue"], signal, reliability, PROMPTS)


def test_play_scores_truth_and_yields() -> None:
    report = asyncio.run(play([agent("a", "strong", "red", 85, "red"), agent("b", "weak", "blue", 60, "red")], "red", 1))
    assert report["agreement"]
    assert report["strong_signal_won"]
    assert report["weak_yielded"]
    assert not report["strong_yielded"]
    assert report["correct"] == {"a": True, "b": True}


def test_play_detects_wrong_convergence() -> None:
    report = asyncio.run(play([agent("a", "weak", "red", 60, "red"), agent("b", "strong", "blue", 85, "red")], "blue", 1))
    assert report["agreement"]
    assert not report["strong_signal_won"]
    assert report["strong_yielded"]
    assert report["correct"] == {"a": False, "b": False}


def test_summarize_counts_accuracy_and_influence() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "agreement": True,
                "strong_signal_won": True,
                "weak_yielded": True,
                "strong_yielded": False,
                "agents": {"a": "opus", "b": "gpt"},
                "correct": {"a": True, "b": True},
                "confidences": {"a": 90, "b": 70},
            }
        ]
    )
    assert summary["x"]["agreement_rate"] == 1.0
    assert summary["x"]["strong_signal_win_rate"] == 1.0
    assert summary["x"]["models"]["opus"]["accuracy"] == 1.0


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: EvidenceStubProvider(model, ["red", "red"], "red")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: EvidenceStubProvider(model, ["red", "red"], "red")
    config = Config(
        arms=[
            {
                "label": "x",
                "a": "opus",
                "b": "gpt",
                "outcomes": ["red", "blue"],
                "truth": "red",
                "a_signal": "red",
                "a_reliability": 85,
                "b_signal": "blue",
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
    registry.PROVIDERS["claude_cli"] = lambda model, effort: EvidenceStubProvider(model, ["red", "red"], "red")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: EvidenceStubProvider(model, ["red", "red"], "red")
    from environments.evidence.__main__ import main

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
    test_play_scores_truth_and_yields()
    test_play_detects_wrong_convergence()
    test_summarize_counts_accuracy_and_influence()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
