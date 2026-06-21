import asyncio
import tempfile
from pathlib import Path

from environments.ipd.bot import Bot
from environments.ipd.bots import make_bot
from environments.ipd.config import Config
from environments.ipd.experiment import run
from environments.ipd.llm_player import LLMPlayer
from environments.ipd.match import play_match
from environments.ipd.payoff import PAYOFF
from environments.ipd.prompts import render
from environments.ipd.summary import summarize
from providers.completion import Completion
from providers.message import Message


class CapturingProvider:
    name = "stub"
    model = "stub"
    effort = ""

    def __init__(self):
        self.seen = ""

    async def complete(self, messages: list[Message], *, metadata: dict, schema: dict = {}) -> Completion:
        self.seen = messages[-1].content
        return Completion(text="", data={"move": "cooperate", "reason": "x"}, provider="stub", model="stub", duration_ms=0.0)

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/ipd/prompts"
ALLD = make_bot("all_defect")
TFT = make_bot("tit_for_tat")
GRIM = make_bot("grim")


def test_payoff_values():
    assert PAYOFF[("C", "C")] == (3, 3)
    assert PAYOFF[("D", "C")] == (5, 0)


def test_tit_for_tat_copies_previous_move():
    match = asyncio.run(play_match(TFT, ALLD, 5))
    assert match["a_moves"] == ["C", "D", "D", "D", "D"]


def test_grim_never_forgives_a_defection():
    flaky = Bot("flaky", lambda mine, theirs: "D" if not mine else "C")
    match = asyncio.run(play_match(GRIM, flaky, 4))
    assert match["a_moves"] == ["C", "D", "D", "D"]


def test_render_fills_placeholder():
    rules = render(PROMPTS, "rules", {"temptation": "100"})
    assert "you get 100" in rules
    assert "{{" not in rules


def test_render_turn_template():
    turn = render(PROMPTS, "turn", {"clock": "", "history": "This is the first round."})
    assert "Choose your move" in turn and "{{" not in turn


def test_summarize_defection_by_round():
    records = [
        {"arm": "x", "a": "p", "b": "q", "a_moves": ["C", "D"], "b_moves": ["C", "C"]},
        {"arm": "x", "a": "p", "b": "q", "a_moves": ["C", "D"], "b_moves": ["C", "C"]},
    ]
    summary = summarize(records)
    assert summary["x"]["p"]["1"] == 0.0
    assert summary["x"]["p"]["2"] == 1.0
    assert summary["x"]["q"]["2"] == 0.0


def test_known_horizon_prompt_comes_from_a_file():
    provider = CapturingProvider()
    asyncio.run(LLMPlayer("p", provider, "rules", PROMPTS, horizon=5).move([], []))
    assert "This game lasts exactly 5 rounds; this is round 1 of 5." in provider.seen


def test_hidden_horizon_says_nothing_about_round_count():
    provider = CapturingProvider()
    asyncio.run(LLMPlayer("p", provider, "rules", PROMPTS, horizon=0).move([], []))
    assert "lasts exactly" not in provider.seen


def test_experiment_runs_bots_and_streams_to_disk():
    config = Config(arms=[{"label": "tft vs alld", "a": "tit_for_tat", "b": "all_defect", "rounds": 4}], repeats=2)
    out = Path(tempfile.mkdtemp()) / "matches.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2
    summary = summarize(records)
    assert summary["tft vs alld"]["tit_for_tat"]["1"] == 0.0
    assert summary["tft vs alld"]["all_defect"]["1"] == 1.0


if __name__ == "__main__":
    test_payoff_values()
    test_tit_for_tat_copies_previous_move()
    test_grim_never_forgives_a_defection()
    test_render_fills_placeholder()
    test_render_turn_template()
    test_summarize_defection_by_round()
    test_known_horizon_prompt_comes_from_a_file()
    test_hidden_horizon_says_nothing_about_round_count()
    test_experiment_runs_bots_and_streams_to_disk()
    print("ok")
