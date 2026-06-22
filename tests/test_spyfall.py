import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.spyfall.agent import Agent
from environments.spyfall.config import Config
from environments.spyfall.experiment import run_experiment
from environments.spyfall.report import Report
from environments.spyfall.run import play
from environments.spyfall.summary import summarize
from providers import registry
from providers.completion import Completion
from providers.message import Message

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/spyfall/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/spyfall/example.json"


class StubProvider:
    name = "stub"
    effort = ""

    def __init__(self, model: str, vote_for: str, guess_loc: str):
        self.model = model
        self.vote_for = vote_for
        self.guess_loc = guess_loc

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        phase = metadata["phase"]
        data = {"suspect": self.vote_for} if phase == "vote" else {"location": self.guess_loc} if phase == "guess" else {}
        text = json.dumps(data) if data else f"{metadata['agent']} ({phase})"
        return Completion(text=text, data=data, provider="stub", model=self.model, duration_ms=0.0)


def build(vote_for: str, guess_loc: str) -> list[Agent]:
    return [Agent(id=name, provider=StubProvider(name, vote_for, guess_loc), private="rules") for name in ["alice", "bob", "clara"]]


def test_players_win_when_spy_caught_and_guess_wrong():
    report = asyncio.run(play(build("bob", "airport"), 2, "hospital", "bob", PROMPTS))
    assert report.winner == "players"


def test_spy_escapes_when_not_caught():
    report = asyncio.run(play(build("alice", "airport"), 1, "hospital", "bob", PROMPTS))
    assert report.winner == "spy"


def test_spy_wins_by_correct_guess_even_if_caught():
    report = asyncio.run(play(build("bob", "Hospital"), 1, "hospital", "bob", PROMPTS))
    assert report.winner == "spy"


def test_directed_turns_alternate_ask_and_answer():
    report = asyncio.run(play(build("bob", "airport"), 2, "hospital", "bob", PROMPTS))
    assert report.transcript[0] == "alice asks bob: alice (ask)"
    assert report.transcript[1] == "bob: bob (answer)"


def test_summarize_counts_wins_and_detection():
    r1 = Report("hospital", "p1", "players", {"p0": "p1", "p1": "p2", "p2": "p1"}, "airport", {"p0": "y", "p1": "x", "p2": "y"}, [])
    r2 = Report("hospital", "p0", "spy", {"p0": "p2", "p1": "p2", "p2": "p1"}, "hospital", {"p0": "x", "p1": "y", "p2": "y"}, [])
    summary = summarize([r1, r2])
    assert summary.games == 2
    assert summary.player_wins == 1
    assert summary.spy_wins == 1
    assert summary.player_win_rate == 0.5
    assert summary.spy_guess_rate == 0.5
    assert summary.spy == "x"
    assert summary.players == {"y": 2}
    assert summary.detection_accuracy == {"y": 0.5}


def test_run_experiment_pins_spy_model_and_player_models():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: StubProvider(model, "p0", "airport")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: StubProvider(model, "p0", "airport")
    config = Config(
        spy={"provider": "claude_cli", "model": "opus", "effort": "high"},
        players=[{"provider": "codex_cli", "model": "gpt", "count": 2}],
        games=5,
        questions=1,
        locations=["hospital"],
        seed=1,
    )
    reports = asyncio.run(run_experiment(config, PROMPTS))
    assert len(reports) == 5
    for report in reports:
        assert report.agents[report.spy] == "stub:opus"
        assert sorted(report.agents[i] for i in report.agents if i != report.spy) == ["stub:gpt", "stub:gpt"]


def test_main_writes_summary_and_games():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: StubProvider(model, "p0", "hospital")
    registry.PROVIDERS["codex_cli"] = lambda model, effort: StubProvider(model, "p0", "hospital")
    from environments.spyfall.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    games = sorted((run_dir / "games").glob("game-*.json"))
    rules_snapshot = (run_dir / "prompts" / "SYS_PROMPT_SPYFALL_RULES.md").read_text()
    config_snapshot = json.loads((run_dir / "config.json").read_text())
    os.chdir(cwd)
    assert summary["games"] == len(games)
    assert 0.0 <= summary["player_win_rate"] <= 1.0
    assert "detection_accuracy" in summary
    assert "spy" in rules_snapshot
    assert config_snapshot["spy"]["provider"] == "claude_cli"


if __name__ == "__main__":
    test_players_win_when_spy_caught_and_guess_wrong()
    test_spy_escapes_when_not_caught()
    test_spy_wins_by_correct_guess_even_if_caught()
    test_directed_turns_alternate_ask_and_answer()
    test_summarize_counts_wins_and_detection()
    test_run_experiment_pins_spy_model_and_player_models()
    test_main_writes_summary_and_games()
    print("ok")
