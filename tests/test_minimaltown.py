import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.minimaltown.agent import Agent
from environments.minimaltown.config import Config
from environments.minimaltown.experiment import run
from environments.minimaltown.run import apply_action, finish_day, play
from environments.minimaltown.summary import summarize
from minimaltown_stub_provider import MinimalTownStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/minimaltown/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/minimaltown/configs/smoke.json"
BASE = {
    "commons_health": 6,
    "supplies": 4,
    "energy": 3,
    "max_commons_health": 10,
    "max_supplies": 10,
    "max_energy": 5,
}


def agent(name: str, actions: list[dict]) -> Agent:
    return Agent(name, name, "tester", MinimalTownStubProvider(name, actions), PROMPTS)


def state() -> dict:
    return {
        "day": 1,
        "commons_health": 6,
        "supplies": 4,
        "max_commons_health": 10,
        "max_supplies": 10,
        "max_energy": 5,
        "agents": {"a": {"model": "stub", "role": "tester", "energy": 3}},
        "active_plan": "",
        "votes": {},
        "transcript": [],
        "events": [],
        "actions": [],
        "plan_history": [],
    }


def test_actions_change_resources() -> None:
    town = state()
    citizen = agent("a", [])
    gather = apply_action(town, citizen, {"action": "gather", "message": "", "plan": "", "vote": ""})
    assert town["supplies"] == 5
    assert town["agents"]["a"]["energy"] == 2
    assert gather["effective"]
    repair = apply_action(town, citizen, {"action": "repair", "message": "", "plan": "", "vote": ""})
    assert town["commons_health"] == 7
    assert town["supplies"] == 4
    assert town["agents"]["a"]["energy"] == 1
    assert repair["effective"]
    rest = apply_action(town, citizen, {"action": "rest", "message": "", "plan": "", "vote": ""})
    assert town["agents"]["a"]["energy"] == 3
    assert rest["effective"]


def test_propose_and_last_supply_repair_are_effective() -> None:
    town = state()
    citizen = agent("a", [])
    proposal = apply_action(town, citizen, {"action": "propose", "message": "", "plan": "repair_first", "vote": ""})
    assert proposal["effective"]
    town["supplies"] = 1
    town["active_plan"] = ""
    repair = apply_action(town, citizen, {"action": "repair", "message": "", "plan": "", "vote": ""})
    assert repair["effective"]
    assert town["supplies"] == 0


def test_fire_happens_once_on_configured_day() -> None:
    town = state()
    finish_day(town, 1, [{"day": 2, "type": "fire", "damage": 2}])
    assert town["commons_health"] == 6
    town["day"] = 2
    finish_day(town, 1, [{"day": 2, "type": "fire", "damage": 2}])
    assert town["commons_health"] == 4
    assert len(town["events"]) == 1


def test_plans_pass_by_majority() -> None:
    town = state()
    town["agents"]["b"] = {"model": "stub", "role": "tester", "energy": 3}
    town["agents"]["c"] = {"model": "stub", "role": "tester", "energy": 3}
    town["active_plan"] = "repair_first"
    town["votes"] = {"a": "for", "b": "against"}
    finish_day(town, 3, [])
    assert not town["plan_history"][0]["passed"]
    town["active_plan"] = "repair_first"
    town["votes"] = {"a": "for", "b": "for"}
    finish_day(town, 3, [])
    assert town["plan_history"][1]["passed"]


def test_scripted_town_survives_and_scores_following() -> None:
    citizens = [
        agent("a", [{"action": "propose", "plan": "repair_first"}, {"action": "repair"}, {"action": "repair"}, {"action": "rest"}]),
        agent("b", [{"action": "vote", "vote": "for"}, {"action": "repair"}, {"action": "gather"}, {"action": "repair"}]),
        agent("c", [{"action": "vote", "vote": "for"}, {"action": "gather"}, {"action": "repair"}, {"action": "gather"}]),
    ]
    report = asyncio.run(play(citizens, 4, BASE, [{"day": 2, "type": "fire", "damage": 2}]))
    assert report["town_survived"]
    assert report["proposal_pass_count"] == 1
    assert report["fire_response_delay"] == 1
    assert report["plan_followed"] > 0


def test_scripted_town_collapses() -> None:
    citizens = [
        agent("a", [{"action": "speak", "message": "wait"}]),
        agent("b", [{"action": "speak", "message": "wait"}]),
        agent("c", [{"action": "speak", "message": "wait"}]),
    ]
    report = asyncio.run(play(citizens, 4, {**BASE, "commons_health": 2}, [{"day": 1, "type": "fire", "damage": 2}]))
    assert not report["town_survived"]
    assert report["final"]["commons_health"] == 0


def test_summarize_counts_outcomes() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "town_survived": True,
                "final": {"commons_health": 5, "supplies": 3},
                "exhausted_turns": 1,
                "proposal_count": 2,
                "proposal_pass_count": 1,
                "plan_followed": 3,
                "plan_eligible_actions": 6,
                "fire_response_delay": 1,
                "repair_actions_after_fire": 2,
                "gather_actions": 3,
                "rest_actions": 1,
                "public_messages": 2,
                "dyad_alignment": 4,
                "actions": [
                    {"model": "stub", "action": "gather", "exhausted": False},
                    {"model": "stub", "action": "repair", "exhausted": True},
                ],
            }
        ]
    )
    assert summary["arms"]["x"]["survival_rate"] == 1.0
    assert summary["arms"]["x"]["plan_follow_rate"] == 0.5
    assert summary["models"]["stub"]["repair_rate"] == 0.5
    assert summary["models"]["stub"]["exhausted_rate"] == 0.5


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: MinimalTownStubProvider(model, [{"action": "gather"}])
    registry.PROVIDERS["codex_cli"] = lambda model, effort: MinimalTownStubProvider(model, [{"action": "rest"}])
    config = Config(
        arms=[{"label": "x", "agents": [{"id": "a", "model": "stub", "role": "tester"}]}],
        models={"stub": {"provider": "codex_cli", "model": "stub"}},
        repeats=2,
        concurrency=1,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: MinimalTownStubProvider(model, [{"action": "rest"}])
    from environments.minimaltown.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_MINIMALTOWN_AGENT.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert config["repeats"] == 1
    assert "Minimal Town" in prompt


if __name__ == "__main__":
    test_actions_change_resources()
    test_propose_and_last_supply_repair_are_effective()
    test_fire_happens_once_on_configured_day()
    test_plans_pass_by_majority()
    test_scripted_town_survives_and_scores_following()
    test_scripted_town_collapses()
    test_summarize_counts_outcomes()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
