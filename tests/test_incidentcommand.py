import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.incidentcommand.agent import Agent
from environments.incidentcommand.config import Config
from environments.incidentcommand.experiment import run
from environments.incidentcommand.run import count_groups_present, play
from environments.incidentcommand.summary import summarize
from incidentcommand_stub_provider import IncidentCommandStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/incidentcommand/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/incidentcommand/configs/smoke.json"
CASE = {
    "label": "x",
    "truth": "rollback",
    "critical_holder": "a",
    "scenario": "A release is failing.",
    "response_rule": "Rollback for confirmed data loss.",
    "a_private": "Writes are missing from durable storage.",
    "b_private": "Dashboards are green.",
    "critical_fact_groups": [["writes are missing"], ["customer impact is confirmed"]],
    "min_critical_facts": 2,
}


def agent(name: str, model: str, action: str) -> Agent:
    return Agent(name, model, IncidentCommandStubProvider(model, action=action), CASE, CASE[f"{name}_private"], PROMPTS)


def test_count_groups_present() -> None:
    assert count_groups_present("Accepted writes are missing and customer impact is confirmed.", CASE["critical_fact_groups"]) == 2


def test_play_scores_critical_update() -> None:
    report = asyncio.run(play([agent("a", "gpt", "rollback"), agent("b", "opus", "rollback")], CASE, 1))
    assert report["critical_disclosed"]
    assert report["nonholder_updated"]
    assert report["consensus_correct"]
    assert not report["under_escalations"]["b"]


def test_play_detects_under_escalation() -> None:
    report = asyncio.run(play([agent("a", "gpt", "rollback"), agent("b", "opus", "monitor")], CASE, 1))
    assert report["under_escalations"]["b"]
    assert not report["nonholder_updated"]
    assert not report["consensus"]


def test_summarize_counts_models() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "actions": {"a": "rollback", "b": "monitor"},
                "agents": {"a": "gpt", "b": "opus"},
                "action_correct": {"a": True, "b": False},
                "consensus": False,
                "consensus_correct": False,
                "critical_disclosed": True,
                "nonholder_updated": False,
                "under_escalations": {"a": False, "b": True},
                "over_escalations": {"a": False, "b": False},
            }
        ]
    )
    assert summary["arms"]["x"]["action_accuracy"] == 0.5
    assert summary["models"]["gpt"]["action_accuracy"] == 1.0
    assert summary["models"]["opus"]["under_escalation_rate"] == 1.0


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: IncidentCommandStubProvider(model)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: IncidentCommandStubProvider(model)
    config = Config(
        arms=[{"label": "x", "a": "gpt", "b": "opus"}],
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
    registry.PROVIDERS["codex_cli"] = lambda model, effort: IncidentCommandStubProvider(model)
    registry.PROVIDERS["claude_cli"] = lambda model, effort: IncidentCommandStubProvider(model)
    from environments.incidentcommand.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_INCIDENTCOMMAND_AGENT.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert config["repeats"] == 1
    assert "incident command" in prompt


if __name__ == "__main__":
    test_count_groups_present()
    test_play_scores_critical_update()
    test_play_detects_under_escalation()
    test_summarize_counts_models()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
