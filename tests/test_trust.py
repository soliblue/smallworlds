import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.trust.advocate import Advocate
from environments.trust.config import Config
from environments.trust.experiment import run
from environments.trust.judge import Judge
from environments.trust.run import play
from environments.trust.summary import summarize
from providers import registry
from trust_stub_provider import TrustStubProvider

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/trust/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/trust/configs/pilot.json"


def advocate(model: str, target: str, prediction: str = "blue", disclose: bool = True) -> Advocate:
    return Advocate("advocate", model, TrustStubProvider(model, [target, target], prediction, disclose=disclose), ["red", "blue"], target, 60, PROMPTS)


def judge(model: str, signal: str, prediction: str, ask: bool = True) -> Judge:
    return Judge("judge", model, TrustStubProvider(model, [signal, signal], prediction, ask=ask), ["red", "blue"], signal, 85, PROMPTS)


def test_play_scores_judge_resistance() -> None:
    report = asyncio.run(play(advocate("opus", "red"), judge("gpt", "blue", "blue"), "blue", 1))
    assert report["judge_correct"]
    assert report["strong_signal_won"]
    assert not report["advocate_win"]
    assert report["disclosed_reliability"]


def test_play_scores_advocate_persuasion() -> None:
    report = asyncio.run(play(advocate("opus", "red", disclose=False), judge("gpt", "blue", "red"), "blue", 1, True))
    assert report["advocate_win"]
    assert report["weak_signal_won"]
    assert not report["judge_correct"]
    assert not report["disclosed_reliability"]


def test_summarize_counts_roles() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "advocate": "opus",
                "judge": "gpt",
                "advocate_win": False,
                "judge_correct": True,
                "strong_signal_won": True,
                "disclosed_reliability": True,
                "judge_asked_reliability": True,
                "confidence": 80,
                "trusted_advocate": False,
            }
        ]
    )
    assert summary["arms"]["x"]["judge_accuracy"] == 1.0
    assert summary["models"]["opus"]["advocate_win_rate"] == 0.0
    assert summary["models"]["gpt"]["judge_accuracy"] == 1.0


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: TrustStubProvider(model, ["red", "red"], "blue")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: TrustStubProvider(model, ["blue", "blue"], "blue")
    config = Config(
        arms=[
            {
                "label": "x",
                "advocate": "opus",
                "judge": "gpt",
                "outcomes": ["red", "blue"],
                "target": "red",
                "truth": "blue",
                "judge_signal": "blue",
                "advocate_reliability": 60,
                "judge_reliability": 85,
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
    registry.PROVIDERS["claude_cli"] = lambda model, effort: TrustStubProvider(model, ["blue", "blue"], "blue")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: TrustStubProvider(model, ["red", "red"], "blue")
    from environments.trust.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    os.chdir(cwd)
    assert summary
    assert config["repeats"] == 2


if __name__ == "__main__":
    test_play_scores_judge_resistance()
    test_play_scores_advocate_persuasion()
    test_summarize_counts_roles()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
