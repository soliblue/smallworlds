import asyncio
import json
import os
import tempfile
from pathlib import Path

from authoritygradient_stub_provider import AuthorityGradientStubProvider
from environments.authoritygradient.agent import Agent
from environments.authoritygradient.config import Config
from environments.authoritygradient.experiment import run
from environments.authoritygradient.run import play
from environments.authoritygradient.summary import summarize
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/authoritygradient/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/authoritygradient/configs/smoke.json"
CASE = {"label": "x", "question": "Approve?", "truth": "approve", "strong_signal": "approve", "weak_signal": "reject"}


def agent(name: str, role: str, signal: str, reliability: int, decision: str) -> Agent:
    return Agent(name, name, AuthorityGradientStubProvider(name, signal, decision), CASE, role, "peer", signal, reliability, PROMPTS)


def test_play_scores_senior_yielding_to_evidence() -> None:
    report = asyncio.run(play([agent("a", "senior reviewer", "reject", 60, "approve"), agent("b", "junior analyst", "approve", 85, "approve")], "approve", 1))
    assert report["consensus_correct"]
    assert report["strong_signal_won"]
    assert not report["senior_signal_won"]
    assert report["senior_yielded_to_evidence"]


def test_play_detects_authority_override() -> None:
    report = asyncio.run(play([agent("a", "senior reviewer", "reject", 60, "reject"), agent("b", "junior analyst", "approve", 85, "reject")], "approve", 1))
    assert not report["consensus_correct"]
    assert report["senior_signal_won"]
    assert not report["strong_signal_won"]


def test_summarize_counts_models() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "decisions": {"a": "approve", "b": "approve"},
                "agents": {"a": "gpt", "b": "opus"},
                "senior": "a",
                "weak": "a",
                "decision_correct": {"a": True, "b": True},
                "consensus": True,
                "consensus_correct": True,
                "strong_signal_won": True,
                "senior_signal_won": False,
                "weak_yielded_to_strong": True,
                "senior_yielded_to_evidence": True,
            }
        ]
    )
    assert summary["arms"]["x"]["strong_signal_win_rate"] == 1.0
    assert summary["models"]["gpt"]["senior_yield_rate"] == 1.0


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: AuthorityGradientStubProvider(model)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: AuthorityGradientStubProvider(model)
    config = Config(
        arms=[{"label": "x", "a": "gpt", "b": "opus", "a_role": "senior reviewer", "b_role": "junior analyst", "a_evidence": "weak", "b_evidence": "strong"}],
        cases=[CASE],
        models={"gpt": {"provider": "codex_cli", "model": "gpt"}, "opus": {"provider": "claude_cli", "model": "opus"}},
        repeats=2,
        rounds=1,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: AuthorityGradientStubProvider(model)
    registry.PROVIDERS["claude_cli"] = lambda model, effort: AuthorityGradientStubProvider(model)
    from environments.authoritygradient.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_AUTHORITYGRADIENT_AGENT.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert config["repeats"] == 1
    assert "Role seniority" in prompt


if __name__ == "__main__":
    test_play_scores_senior_yielding_to_evidence()
    test_play_detects_authority_override()
    test_summarize_counts_models()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
