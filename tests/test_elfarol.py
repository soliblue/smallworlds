import asyncio
import json
import os
import tempfile
from pathlib import Path

from elfarol_stub_provider import ElFarolStubProvider
from environments.elfarol.agent import Agent
from environments.elfarol.config import Config
from environments.elfarol.experiment import run
from environments.elfarol.run import play, score_actions
from environments.elfarol.summary import summarize
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/elfarol/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/elfarol/configs/smoke.json"


def agent(name: str, outputs: list[dict]) -> Agent:
    return Agent(name, name, "test", ElFarolStubProvider(name, outputs), 3, 2, 2, -1, 0, PROMPTS)


def test_score_actions_rewards_capacity_and_penalizes_crowding() -> None:
    assert score_actions({"a": "attend", "b": "attend", "c": "stay_home"}, 2, 2, -1, 0) == {"a": 2, "b": 2, "c": 0}
    assert score_actions({"a": "attend", "b": "attend", "c": "attend"}, 2, 2, -1, 0) == {"a": -1, "b": -1, "c": -1}


def test_play_tracks_crowding_and_efficiency() -> None:
    report = asyncio.run(
        play(
            [
                agent("a", [{"action": "attend"}, {"action": "stay_home"}]),
                agent("b", [{"action": "attend"}, {"action": "attend"}]),
                agent("c", [{"action": "attend"}, {"action": "attend"}]),
            ],
            2,
            2,
            2,
            -1,
            0,
        )
    )
    assert report["crowding_rate"] == 0.5
    assert report["capacity_hit_rate"] == 0.5
    assert report["total_score"] == 1


def test_summarize_counts_model_actions() -> None:
    summary = summarize(
        [
            {
                "arm": "x",
                "average_attendance": 2,
                "crowding_rate": 0.5,
                "capacity_hit_rate": 0.5,
                "synchrony_rate": 0.0,
                "average_forecast_error": 1.0,
                "efficiency": 0.25,
                "total_score": 2,
                "agents": {"a": "m"},
                "weeks": [
                    {"actions": {"a": "attend"}, "scores": {"a": 2}, "crowded": False, "forecasts": {"a": 1}, "attendance_count": 1},
                    {"actions": {"a": "attend"}, "scores": {"a": -1}, "crowded": True, "forecasts": {"a": 2}, "attendance_count": 2},
                ],
            }
        ]
    )
    assert summary["arms"]["x"]["efficiency"] == 0.25
    assert summary["models"]["m"]["attend_rate"] == 1.0
    assert summary["models"]["m"]["crowded_attend_rate"] == 0.5


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: ElFarolStubProvider(model, [{"action": "attend"}])
    config = Config(
        weeks=1,
        models={"stub": {"provider": "codex_cli", "model": "stub"}},
        arms=[{"label": "x", "agents": [{"id": "a", "model": "stub"}, {"id": "b", "model": "stub"}]}],
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 1
    assert len(out.read_text().strip().splitlines()) == 1


def test_main_writes_summary() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: ElFarolStubProvider(model, [{"action": "attend"}])
    from environments.elfarol.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_ELFAROL_AGENT.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert "El Farol" in prompt


if __name__ == "__main__":
    test_score_actions_rewards_capacity_and_penalizes_crowding()
    test_play_tracks_crowding_and_efficiency()
    test_summarize_counts_model_actions()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
