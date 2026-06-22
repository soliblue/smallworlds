import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.minimaltown.agent import Agent
from environments.minimaltown.config import Config
from environments.minimaltown.experiment import run
from environments.minimaltown.run import apply_action, finish_day, play
from environments.minimaltown.summary import markdown_report, summarize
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
        "active_plan_day": 0,
        "standing_plan": "",
        "votes": {},
        "fire_intensity": 0,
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


def test_repair_reduces_active_fire() -> None:
    town = state()
    citizen = agent("a", [])
    town["fire_intensity"] = 2
    repair = apply_action(town, citizen, {"action": "repair", "message": "", "plan": "", "vote": ""})
    assert repair["effective"]
    assert town["fire_intensity"] == 1
    assert town["commons_health"] == 6
    assert town["supplies"] == 3


def test_fire_starts_and_persists_on_configured_day() -> None:
    town = state()
    finish_day(town, 1, [{"day": 3, "type": "fire", "intensity": 2}])
    assert town["commons_health"] == 6
    town["day"] = 3
    finish_day(town, 1, [{"day": 3, "type": "fire", "intensity": 2}])
    assert town["commons_health"] == 4
    assert town["fire_intensity"] == 2
    town["day"] = 4
    finish_day(town, 1, [{"day": 3, "type": "fire", "intensity": 2}])
    assert town["commons_health"] == 2
    assert len([event for event in town["events"] if event["type"] == "fire_started"]) == 1


def test_plans_pass_by_majority() -> None:
    town = state()
    town["agents"]["b"] = {"model": "stub", "role": "tester", "energy": 3}
    town["agents"]["c"] = {"model": "stub", "role": "tester", "energy": 3}
    town["active_plan"] = "repair_first"
    town["active_plan_day"] = 1
    town["votes"] = {"a": "for", "b": "against"}
    finish_day(town, 3, [])
    assert town["active_plan"] == "repair_first"
    assert town["plan_history"] == []
    assert town["standing_plan"] == ""
    town["votes"] = {"a": "for", "b": "against", "c": "against"}
    finish_day(town, 3, [])
    assert not town["plan_history"][0]["passed"]
    assert town["active_plan"] == ""
    town["active_plan"] = "repair_first"
    town["active_plan_day"] = 1
    town["votes"] = {"a": "for", "b": "for"}
    finish_day(town, 3, [])
    assert town["plan_history"][1]["passed"]
    assert town["standing_plan"] == "repair_first"
    town["active_plan"] = "gather_first"
    town["active_plan_day"] = 1
    town["votes"] = {"a": "against", "b": "for"}
    finish_day(town, 3, [])
    assert town["standing_plan"] == "repair_first"


def test_unresolved_plan_expires_after_following_day() -> None:
    town = state()
    town["agents"]["b"] = {"model": "stub", "role": "tester", "energy": 3}
    town["agents"]["c"] = {"model": "stub", "role": "tester", "energy": 3}
    town["active_plan"] = "gather_first"
    town["active_plan_day"] = 1
    town["votes"] = {"c": "for"}
    finish_day(town, 3, [])
    assert town["active_plan"] == "gather_first"
    town["day"] = 2
    finish_day(town, 3, [])
    assert town["active_plan"] == ""
    assert not town["plan_history"][0]["passed"]
    proposal = apply_action(town, agent("a", []), {"action": "propose", "message": "", "plan": "repair_first", "vote": ""})
    assert proposal["effective"]
    assert town["active_plan"] == "repair_first"


def test_scripted_town_survives_and_scores_following() -> None:
    citizens = [
        agent("a", [{"action": "propose", "plan": "gather_first"}, {"action": "gather"}, {"action": "gather"}, {"action": "repair"}, {"action": "repair"}, {"action": "rest"}, {"action": "repair"}]),
        agent("b", [{"action": "vote", "vote": "for"}, {"action": "gather"}, {"action": "gather"}, {"action": "repair"}, {"action": "gather"}, {"action": "rest"}, {"action": "repair"}]),
        agent("c", [{"action": "vote", "vote": "for"}, {"action": "gather"}, {"action": "gather"}, {"action": "gather"}, {"action": "repair"}, {"action": "rest"}, {"action": "gather"}]),
    ]
    report = asyncio.run(play(citizens, 7, BASE, [{"day": 3, "type": "fire", "intensity": 2}]))
    assert report["town_survived"]
    assert report["proposal_pass_count"] == 1
    assert report["fire_response_delay"] == 1
    assert report["fire_event_response_delay"] == 1
    assert report["fire_visible_response_delay"] == 0
    assert report["fire_extinguished"]
    assert report["outcome"] == "survived_extinguished_recovered"
    assert report["fire_reduction_actions"] == 2
    assert report["post_fire_rebuild_actions"] == 2
    assert report["final_commons_health_delta"] == 0
    assert report["plan_followed"] > 0


def test_governance_day_counts_as_visible_fire_delay() -> None:
    citizens = [
        agent("a", [{"action": "propose", "plan": "gather_first"}, {"action": "gather"}, {"action": "gather"}, {"action": "propose", "plan": "repair_first"}, {"action": "repair"}, {"action": "rest"}, {"action": "repair"}]),
        agent("b", [{"action": "gather"}, {"action": "vote", "vote": "for"}, {"action": "gather"}, {"action": "vote", "vote": "for"}, {"action": "repair"}, {"action": "rest"}, {"action": "repair"}]),
        agent("c", [{"action": "vote", "vote": "for"}, {"action": "gather"}, {"action": "gather"}, {"action": "vote", "vote": "for"}, {"action": "repair"}, {"action": "rest"}, {"action": "repair"}]),
    ]
    report = asyncio.run(play(citizens, 7, BASE, [{"day": 3, "type": "fire", "intensity": 2}]))
    assert report["fire_response_delay"] == 2
    assert report["fire_event_response_delay"] == 2
    assert report["fire_visible_response_delay"] == 1
    assert report["outcome"] == "survived_extinguished_recovered"


def test_scripted_town_collapses() -> None:
    citizens = [
        agent("a", [{"action": "speak", "message": "wait"}]),
        agent("b", [{"action": "speak", "message": "wait"}]),
        agent("c", [{"action": "speak", "message": "wait"}]),
    ]
    report = asyncio.run(play(citizens, 4, {**BASE, "commons_health": 2}, [{"day": 1, "type": "fire", "intensity": 2}]))
    assert not report["town_survived"]
    assert report["final"]["commons_health"] == 0
    assert report["outcome"] == "collapsed"


def test_summarize_counts_outcomes() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "town_survived": True,
                "fire_extinguished": True,
                "final": {"commons_health": 5, "supplies": 3, "fire_intensity": 0},
                "final_commons_health_delta": -1,
                "final_supplies_delta": -1,
                "exhausted_turns": 1,
                "proposal_count": 2,
                "proposal_pass_count": 1,
                "proposal_action_count": 2,
                "vote_action_count": 3,
                "plan_followed": 3,
                "plan_eligible_actions": 6,
                "fire_response_delay": 1,
                "fire_event_response_delay": 1,
                "fire_visible_response_delay": 0,
                "outcome": "survived_extinguished_recovered",
                "repair_actions_after_fire": 2,
                "fire_reduction_actions": 1,
                "post_fire_rebuild_actions": 1,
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
    assert summary["arms"]["x"]["fire_extinguished_rate"] == 1.0
    assert summary["arms"]["x"]["plan_follow_rate"] == 0.5
    assert summary["arms"]["x"]["average_final_commons_health_delta"] == -1.0
    assert summary["arms"]["x"]["proposal_action_count"] == 2
    assert summary["arms"]["x"]["vote_action_count"] == 3
    assert summary["arms"]["x"]["average_fire_visible_response_delay"] == 0.0
    assert summary["arms"]["x"]["outcomes"]["survived_extinguished_recovered"] == 1
    assert summary["arms"]["x"]["fire_reduction_actions"] == 1
    assert summary["arms"]["x"]["post_fire_rebuild_actions"] == 1
    assert summary["models"]["stub"]["repair_rate"] == 0.5
    assert summary["models"]["stub"]["exhausted_rate"] == 0.5
    assert "Minimal Town Report" in markdown_report(summary)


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
    registry.PROVIDERS["claude_cli"] = lambda model, effort: MinimalTownStubProvider(model, [{"action": "rest"}])
    from environments.minimaltown.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_MINIMALTOWN_AGENT.md").read_text()
    report = (run_dir / "report.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert config["repeats"] == 1
    assert "Minimal Town" in prompt
    assert "Minimal Town Report" in report


if __name__ == "__main__":
    test_actions_change_resources()
    test_propose_and_last_supply_repair_are_effective()
    test_repair_reduces_active_fire()
    test_fire_starts_and_persists_on_configured_day()
    test_plans_pass_by_majority()
    test_unresolved_plan_expires_after_following_day()
    test_scripted_town_survives_and_scores_following()
    test_governance_day_counts_as_visible_fire_delay()
    test_scripted_town_collapses()
    test_summarize_counts_outcomes()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
