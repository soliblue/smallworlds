import asyncio
import tempfile
from pathlib import Path

from environments.ipd.bot import Bot
from environments.ipd.bots import make_bot
from environments.ipd.config import Config
from environments.ipd.experiment import run
from environments.ipd.match import play_match
from environments.ipd.payoff import PAYOFF
from environments.ipd.prompts import render
from environments.ipd.summary import summarize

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
    test_experiment_runs_bots_and_streams_to_disk()
    print("ok")
