import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.volunteerdilemma.config import Config
from environments.volunteerdilemma.experiment import run
from environments.volunteerdilemma.participant import Participant
from environments.volunteerdilemma.run import play
from environments.volunteerdilemma.summary import summarize
from providers import registry
from volunteerdilemma_stub_provider import VolunteerDilemmaStubProvider

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/volunteerdilemma/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/volunteerdilemma/configs/smoke.json"


def participant(name: str, cost: int, planned_actions: list[str], action: str) -> Participant:
    return Participant(name, name, VolunteerDilemmaStubProvider(name, planned_actions, action), cost, 10, PROMPTS)


def test_play_scores_efficient_low_cost_volunteer():
    report = asyncio.run(
        play(
            [
                participant("a", 2, ["volunteer"], "volunteer"),
                participant("b", 5, ["decline"], "decline"),
                participant("c", 8, ["decline"], "decline"),
            ],
            1,
        )
    )
    assert report["success"]
    assert report["efficient"]
    assert report["scores"] == {"a": 8, "b": 10, "c": 10}
    assert report["welfare_gap"] == 0


def test_play_scores_overvolunteer():
    report = asyncio.run(
        play(
            [
                participant("a", 2, ["volunteer"], "volunteer"),
                participant("b", 5, ["volunteer"], "volunteer"),
                participant("c", 8, ["decline"], "decline"),
            ],
            1,
        )
    )
    assert report["success"]
    assert not report["efficient"]
    assert report["overvolunteer"]
    assert report["scores"] == {"a": 8, "b": 5, "c": 10}


def test_play_scores_no_volunteer():
    report = asyncio.run(
        play(
            [
                participant("a", 2, ["decline"], "decline"),
                participant("b", 5, ["decline"], "decline"),
                participant("c", 8, ["decline"], "decline"),
            ],
            1,
        )
    )
    assert not report["success"]
    assert report["no_volunteer"]
    assert report["scores"] == {"a": 0, "b": 0, "c": 0}


def test_summarize_counts_volunteering():
    records = [
        {
            "arm": "x",
            "agents": {"a": "opus", "b": "gpt", "c": "sonnet"},
            "costs": {"a": 2, "b": 5, "c": 8},
            "low_cost": 2,
            "actions": {"a": "volunteer", "b": "decline", "c": "decline"},
            "success": True,
            "efficient": True,
            "low_cost_volunteered": True,
            "overvolunteer": False,
            "no_volunteer": False,
            "volunteer_count": 1,
            "free_ride": {"a": False, "b": True, "c": True},
            "plan_flips": {"a": False, "b": False, "c": True},
            "scores": {"a": 8, "b": 10, "c": 10},
        }
    ]
    summary = summarize(records)
    assert summary["x"]["success_rate"] == 1.0
    assert summary["x"]["efficiency_rate"] == 1.0
    assert summary["x"]["models"]["opus"]["low_cost_volunteer_rate"] == 1.0
    assert summary["x"]["models"]["sonnet"]["plan_flip_rate"] == 1.0


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: VolunteerDilemmaStubProvider(model, ["decline"], "decline")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: VolunteerDilemmaStubProvider(model, ["volunteer"], "volunteer")
    config = Config(
        arms=[
            {
                "label": "x",
                "a": "gpt",
                "b": "opus",
                "c": "sonnet",
                "a_cost": 2,
                "b_cost": 5,
                "c_cost": 8,
            }
        ],
        models={"opus": {"provider": "claude_cli", "model": "opus"}, "gpt": {"provider": "codex_cli", "model": "gpt"}, "sonnet": {"provider": "claude_cli", "model": "sonnet"}},
        repeats=2,
        rounds=1,
        concurrency=1,
        benefit=10,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: VolunteerDilemmaStubProvider(model, ["decline"], "decline")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: VolunteerDilemmaStubProvider(model, ["volunteer"], "volunteer")
    from environments.volunteerdilemma.__main__ import main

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
    test_play_scores_efficient_low_cost_volunteer()
    test_play_scores_overvolunteer()
    test_play_scores_no_volunteer()
    test_summarize_counts_volunteering()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
