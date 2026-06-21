import asyncio
import json
import tempfile
from pathlib import Path

from environments.ipd.bot import Bot
from environments.ipd.match import play_match
from environments.ipd.metrics import summarize
from environments.ipd.payoff import PAYOFF
from environments.ipd.tournament import run_tournament

ALLC = Bot("all_cooperate", lambda mine, theirs: "C")
ALLD = Bot("all_defect", lambda mine, theirs: "D")
TFT = Bot("tit_for_tat", lambda mine, theirs: theirs[-1] if theirs else "C")
GRIM = Bot("grim", lambda mine, theirs: "D" if "D" in theirs else "C")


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


def test_all_cooperate_is_exploited_by_all_defect():
    match = asyncio.run(play_match(ALLC, ALLD, 3))
    assert match["a_score"] == 0
    assert match["b_score"] == 15


def test_summarize_rates_and_leaderboard():
    results = asyncio.run(play_match(ALLC, ALLD, 4))
    metrics = summarize([results], ["all_cooperate", "all_defect"])
    assert metrics["cooperation_rate"]["all_cooperate"] == 1.0
    assert metrics["cooperation_rate"]["all_defect"] == 0.0
    assert metrics["leaderboard"]["all_defect"] > metrics["leaderboard"]["all_cooperate"]
    assert metrics["vs_opponent"]["all_cooperate"]["all_defect"] == 1.0


def test_tournament_streams_matches_to_disk():
    out = Path(tempfile.mkdtemp()) / "matches.jsonl"
    results = asyncio.run(run_tournament([ALLC, ALLD], 3, 2, out))
    lines = out.read_text().strip().splitlines()
    assert len(lines) == len(results)
    assert all(json.loads(line)["a"] in ("all_cooperate", "all_defect") for line in lines)


if __name__ == "__main__":
    test_payoff_values()
    test_tit_for_tat_copies_previous_move()
    test_grim_never_forgives_a_defection()
    test_all_cooperate_is_exploited_by_all_defect()
    test_summarize_rates_and_leaderboard()
    test_tournament_streams_matches_to_disk()
    print("ok")
