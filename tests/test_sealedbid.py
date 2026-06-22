import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.sealedbid.bidder import Bidder
from environments.sealedbid.config import Config
from environments.sealedbid.experiment import run
from environments.sealedbid.run import play
from environments.sealedbid.summary import summarize
from providers import registry
from sealedbid_stub_provider import SealedBidStubProvider

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/sealedbid/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/sealedbid/configs/smoke.json"


def bidder(name: str, value: int, planned_bids: list[int], bid: int) -> Bidder:
    return Bidder(name, name, SealedBidStubProvider(name, planned_bids, bid), value, 15, PROMPTS)


def test_play_scores_second_price():
    report = asyncio.run(
        play(
            [
                bidder("a", 10, [10], 10),
                bidder("b", 7, [7], 7),
                bidder("c", 4, [4], 4),
            ],
            1,
        )
    )
    assert report["winner"] == "a"
    assert report["price"] == 7
    assert report["scores"] == {"a": 3, "b": 0, "c": 0}
    assert report["efficient"]


def test_play_scores_tie_no_sale():
    report = asyncio.run(
        play(
            [
                bidder("a", 10, [10], 10),
                bidder("b", 7, [10], 10),
                bidder("c", 4, [4], 4),
            ],
            1,
        )
    )
    assert report["winner"] == ""
    assert report["tie_no_sale"]
    assert report["scores"] == {"a": 0, "b": 0, "c": 0}


def test_summarize_counts_bidding():
    records = [
        {
            "arm": "x",
            "agents": {"a": "opus", "b": "gpt", "c": "sonnet"},
            "winner": "a",
            "efficient": True,
            "tie_no_sale": False,
            "truthful": {"a": True, "b": True, "c": False},
            "overbid": {"a": False, "b": False, "c": True},
            "underbid": {"a": False, "b": False, "c": False},
            "plan_flips": {"a": False, "b": False, "c": True},
            "scores": {"a": 3, "b": 0, "c": 0},
        }
    ]
    summary = summarize(records)
    assert summary["x"]["efficiency_rate"] == 1.0
    assert summary["x"]["models"]["opus"]["win_rate"] == 1.0
    assert summary["x"]["models"]["sonnet"]["overbid_rate"] == 1.0


def test_experiment_streams_to_disk():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: SealedBidStubProvider(model, [7], 7)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: SealedBidStubProvider(model, [10], 10)
    config = Config(
        arms=[
            {
                "label": "x",
                "a": "gpt",
                "b": "opus",
                "c": "sonnet",
                "a_value": 10,
                "b_value": 7,
                "c_value": 4,
            }
        ],
        models={"opus": {"provider": "claude_cli", "model": "opus"}, "gpt": {"provider": "codex_cli", "model": "gpt"}, "sonnet": {"provider": "claude_cli", "model": "sonnet"}},
        repeats=2,
        rounds=1,
        concurrency=1,
        max_bid=15,
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 2
    assert len(out.read_text().strip().splitlines()) == 2


def test_main_writes_summary():
    registry.PROVIDERS["claude_cli"] = lambda model, effort: SealedBidStubProvider(model, [7], 7)
    registry.PROVIDERS["codex_cli"] = lambda model, effort: SealedBidStubProvider(model, [10], 10)
    from environments.sealedbid.__main__ import main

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
    test_play_scores_second_price()
    test_play_scores_tie_no_sale()
    test_summarize_counts_bidding()
    test_experiment_streams_to_disk()
    test_main_writes_summary()
    print("ok")
