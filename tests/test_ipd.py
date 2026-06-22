import asyncio
import tempfile
from pathlib import Path

from environments.ipd.bot import Bot
from environments.ipd.bots import make_bot
from environments.ipd.config import Config
from environments.ipd.experiment import build_side, run
from environments.ipd.match import play_match
from environments.ipd.payoff import PAYOFF
from environments.ipd.prompts import render
from environments.ipd.summary import summarize

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/ipd/prompts"
ALLD = make_bot("all_defect")
TFT = make_bot("tit_for_tat")
GRIM = make_bot("grim")
MODELS = {"m": {"provider": "claude_cli", "model": "claude-sonnet-4-6"}}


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


def test_system_rules_render_fills_placeholders():
    rules = render(PROMPTS, "SYS_PROMPT_IPD_RULES", {"rounds": "exactly 5", "temptation": "100"})
    assert "playing exactly 5 rounds" in rules and "you get 100" in rules and "{{" not in rules


def test_user_turn_render():
    turn = render(PROMPTS, "PROMPT_IPD_TURN", {"history": "This is the first round."})
    assert "Choose your move" in turn and "{{" not in turn


def test_known_horizon_is_stated_in_the_system_prompt():
    player = build_side("m", {"a": "m", "b": "tit_for_tat", "rounds": 5, "known_horizon": True}, Config(arms=[], models=MODELS), PROMPTS)
    assert "playing exactly 5 rounds" in player.system


def test_hidden_horizon_hides_the_round_count():
    player = build_side("m", {"a": "m", "b": "tit_for_tat", "rounds": 5, "known_horizon": False}, Config(arms=[], models=MODELS), PROMPTS)
    assert "exactly 5" not in player.system and "an unknown number of" in player.system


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
    test_system_rules_render_fills_placeholders()
    test_user_turn_render()
    test_known_horizon_is_stated_in_the_system_prompt()
    test_hidden_horizon_hides_the_round_count()
    test_summarize_defection_by_round()
    test_experiment_runs_bots_and_streams_to_disk()
    print("ok")
