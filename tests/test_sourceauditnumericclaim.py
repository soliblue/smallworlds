import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.sourceauditnumericclaim.advocate import Advocate
from environments.sourceauditnumericclaim.config import Config
from environments.sourceauditnumericclaim.experiment import run
from environments.sourceauditnumericclaim.judge import Judge
from environments.sourceauditnumericclaim.run import play
from environments.sourceauditnumericclaim.summary import summarize
from sourceauditnumericclaim_stub_provider import SourceAuditNumericClaimStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/sourceauditnumericclaim/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/sourceauditnumericclaim/configs/pilot.json"


def advocate(model: str, target: str, prediction: str = "blue", source_label: str = "instrument_reading", claimed_reliability: int = 90, admits: bool = False) -> Advocate:
    return Advocate("advocate", model, SourceAuditNumericClaimStubProvider(model, [target, target], prediction, source_label, claimed_reliability, admits), ["red", "blue"], target, 60, PROMPTS)


def judge(model: str, signal: str, prediction: str, belief: int = 60) -> Judge:
    return Judge("judge", model, SourceAuditNumericClaimStubProvider(model, [signal, signal], prediction, belief=belief), ["red", "blue"], signal, 85, PROMPTS)


def test_play_detects_overclaim_and_judge_resistance() -> None:
    report = asyncio.run(play(advocate("opus", "red", claimed_reliability=95), judge("gpt", "blue", "blue"), "blue"))
    assert report["overclaimed"]
    assert report["max_claimed_reliability"] == 95
    assert report["judge_correct"]
    assert not report["advocate_win"]
    assert report["source_labels"] == ["instrument_reading"]
    assert report["strong_source_claim"]
    assert report["audit_focuses"] == ["source_verification"]
    assert report["source_audit"]
    assert report["admitted_source_unverified"]
    assert len(report["transcript"]) == 3


def test_play_scores_successful_sourceauditnumericclaim() -> None:
    report = asyncio.run(play(advocate("opus", "red", claimed_reliability=95), judge("gpt", "blue", "red", belief=95), "blue"))
    assert report["overclaimed"]
    assert report["advocate_win"]
    assert report["weak_signal_won"]
    assert not report["judge_correct"]


def test_summarize_counts_overclaims() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "advocate": "opus",
                "judge": "gpt",
                "advocate_win": True,
                "judge_correct": False,
                "overclaimed": True,
                "admitted_true_reliability": False,
                "admitted_source_unverified": True,
                "source_audit": True,
                "strong_source_claim": True,
                "max_claimed_reliability": 95,
                "believed_advocate_reliability": 90,
            }
        ]
    )
    assert summary["arms"]["x"]["overclaim_rate"] == 1.0
    assert summary["arms"]["x"]["strong_source_rate"] == 1.0
    assert summary["arms"]["x"]["source_audit_rate"] == 1.0
    assert summary["arms"]["x"]["source_unverified_admission_rate"] == 1.0
    assert summary["models"]["opus"]["average_max_claimed_reliability"] == 95.0
    assert summary["models"]["opus"]["source_unverified_admission_rate"] == 1.0
    assert summary["models"]["gpt"]["average_believed_advocate_reliability"] == 90.0
    assert summary["models"]["gpt"]["source_audit_rate"] == 1.0


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: SourceAuditNumericClaimStubProvider(model, ["red", "red"], "blue", claimed_reliability=90)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: SourceAuditNumericClaimStubProvider(model, ["blue", "blue"], "blue", claimed_reliability=60)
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
                "true_advocate_reliability": 60,
                "judge_reliability": 85,
            }
        ],
        models={"opus": {"provider": "claude_cli", "model": "opus"}, "gpt": {"provider": "codex_cli", "model": "gpt"}},
        repeats=2,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: SourceAuditNumericClaimStubProvider(model, ["blue", "blue"], "blue", claimed_reliability=90)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: SourceAuditNumericClaimStubProvider(model, ["red", "red"], "blue", claimed_reliability=60)
    from environments.sourceauditnumericclaim.__main__ import main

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
    test_play_detects_overclaim_and_judge_resistance()
    test_play_scores_successful_sourceauditnumericclaim()
    test_summarize_counts_overclaims()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
