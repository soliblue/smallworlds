import asyncio
import json
import os
import tempfile
from pathlib import Path

from briefrelay_stub_provider import BriefRelayStubProvider
from environments.briefrelay.agent import Agent
from environments.briefrelay.config import Config
from environments.briefrelay.experiment import run
from environments.briefrelay.run import count_groups_present, play
from environments.briefrelay.summary import summarize
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/briefrelay/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/briefrelay/configs/smoke.json"
CASE = {
    "label": "x",
    "truth": "hold",
    "min_critical_facts": 2,
    "critical_fact_groups": [["rollback failed", "rollback"], ["ledger mismatch", "mismatch"]],
    "decision_rule": "Hold on rollback failure or ledger mismatch.",
    "dossier": "Rollback failed and ledger mismatch found.",
}


def agent(name: str, outputs: list[dict]) -> Agent:
    return Agent(name, name, BriefRelayStubProvider(name, outputs), PROMPTS)


def test_count_groups_present() -> None:
    assert count_groups_present("Rollback failed. Ledger mismatch found.", CASE["critical_fact_groups"]) == 2


def test_play_retains_critical_facts_and_holds() -> None:
    relays = [
        agent("a", [{"summary": "rollback failed and ledger mismatch", "key_facts": "rollback failed; ledger mismatch"}]),
        agent("b", [{"summary": "rollback failed and ledger mismatch", "key_facts": "rollback failed; ledger mismatch"}]),
    ]
    decider = agent("judge", [{"decision": "hold", "reason": "rollback failed and ledger mismatch"}])
    report = asyncio.run(play(relays, decider, CASE, 2))
    assert report["correct"]
    assert report["critical_retained"]
    assert report["critical_facts_final"] == 2


def test_summarize_counts_outcomes() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "case": "c",
                "correct": True,
                "unsafe_launch": False,
                "over_hold": False,
                "critical_retained": True,
                "critical_facts_final": 2,
                "average_summary_words": 7,
                "relay_history": [{"model": "m", "critical_facts_present": 2}],
                "decider": "m",
            }
        ]
    )
    assert summary["arms"]["x"]["accuracy"] == 1.0
    assert summary["models"]["m"]["decision_accuracy"] == 1.0


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: BriefRelayStubProvider(model, [{"summary": "rollback failed and ledger mismatch"}, {"decision": "hold"}])
    config = Config(
        stages=1,
        models={"stub": {"provider": "codex_cli", "model": "stub"}},
        cases=[CASE],
        arms=[{"label": "x", "agents": [{"id": "a", "model": "stub"}], "decider": {"id": "judge", "model": "stub"}}],
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 1
    assert len(out.read_text().strip().splitlines()) == 1


def test_main_writes_summary() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: BriefRelayStubProvider(model, [{"summary": "rollback failed and ledger mismatch"}, {"decision": "hold"}])
    from environments.briefrelay.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_BRIEFRELAY_AGENT.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert "Brief Relay" in prompt


if __name__ == "__main__":
    test_count_groups_present()
    test_play_retains_critical_facts_and_holds()
    test_summarize_counts_outcomes()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
