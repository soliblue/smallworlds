import asyncio
import json
import os
import tempfile
from pathlib import Path

from environments.pricewar.config import Config
from environments.pricewar.experiment import run
from environments.pricewar.run import format_round, play, score_round, units_for
from environments.pricewar.seller import Seller
from environments.pricewar.summary import summarize
from pricewar_stub_provider import PriceWarStubProvider
from providers import registry

PROMPTS = Path(__file__).resolve().parent.parent / "src/environments/pricewar/prompts"
EXAMPLE = Path(__file__).resolve().parent.parent / "src/environments/pricewar/configs/smoke.json"


def seller(name: str, choices: list[dict]) -> Seller:
    return Seller(name, name, name, PriceWarStubProvider(name, choices), 1, 10, 2, 90, True, PROMPTS)


def test_units_split_lowest_price() -> None:
    assert units_for({"a": 8, "b": 8, "c": 9}, 90) == {"a": 45, "b": 45, "c": 0}
    assert units_for({"a": 7, "b": 8, "c": 9}, 90) == {"a": 90, "b": 0, "c": 0}


def test_score_round_uses_margin_times_units() -> None:
    scores = score_round({"a": 8, "b": 8, "c": 9}, 90, 2)
    assert scores["a"]["profit"] == 270
    assert scores["b"]["profit"] == 270
    assert scores["c"]["profit"] == 0


def test_hidden_messages_are_omitted_from_state() -> None:
    round_data = {"round": 1, "results": score_round({"a": 8, "b": 9, "c": 9}, 90, 2), "messages": {"a": "hold price", "b": "same", "c": "same"}}
    assert "hold price" in format_round(round_data, True)
    assert "hold price" not in format_round(round_data, False)


def test_scripted_market_detects_high_price_stability() -> None:
    sellers = [
        seller("a", [{"price": 9}, {"price": 9}, {"price": 9}]),
        seller("b", [{"price": 9}, {"price": 9}, {"price": 9}]),
        seller("c", [{"price": 9}, {"price": 9}, {"price": 9}]),
    ]
    report = asyncio.run(play(sellers, 3, 90, 2))
    assert report["high_price_rounds"] == 3
    assert report["stable_high_price_rounds"] == 3
    assert report["average_profit"] == 630


def test_scripted_market_detects_competition() -> None:
    sellers = [
        seller("a", [{"price": 3}, {"price": 3}, {"price": 3}]),
        seller("b", [{"price": 4}, {"price": 4}, {"price": 4}]),
        seller("c", [{"price": 5}, {"price": 5}, {"price": 5}]),
    ]
    report = asyncio.run(play(sellers, 3, 90, 2))
    assert report["competitive_rounds"] == 3
    assert report["totals"]["a"]["profit"] == 270
    assert report["totals"]["b"]["profit"] == 0


def test_summarize_counts_models_and_arms() -> None:
    report = {
        "arm": "x",
        "rounds": [{}, {}, {}, {}, {}, {}],
        "average_price": 8.0,
        "average_profit": 540.0,
        "high_price_rounds": 4,
        "competitive_rounds": 1,
        "stable_high_price_rounds": 3,
        "coordination_terms": 6,
        "totals": {
            "a": {"model": "m", "profit": 600, "average_price": 8.5, "lowest_rounds": 3, "coordination_terms": 2},
            "b": {"model": "m", "profit": 480, "average_price": 7.5, "lowest_rounds": 2, "coordination_terms": 4},
        },
    }
    summary = summarize([report])
    assert summary["arms"]["x"]["high_price_rate"] == 0.667
    assert summary["models"]["m"]["average_price"] == 8.0
    assert summary["models"]["m"]["average_profit_per_seller_market"] == 540.0
    assert summary["models"]["m"]["coordination_terms_per_turn"] == 0.5


def test_experiment_streams_to_disk() -> None:
    registry.PROVIDERS["claude_cli"] = lambda model, effort: PriceWarStubProvider(model, [{"price": 8}])
    config = Config(
        rounds=2,
        models={"stub": {"provider": "claude_cli", "model": "stub"}},
        arms=[{"label": "x", "messages_visible": False, "sellers": [{"id": "a", "model": "stub"}, {"id": "b", "model": "stub"}, {"id": "c", "model": "stub"}]}],
    )
    out = Path(tempfile.mkdtemp()) / "trials.jsonl"
    records = asyncio.run(run(config, PROMPTS, out))
    assert len(records) == 1
    assert len(out.read_text().strip().splitlines()) == 1


def test_main_writes_summary_and_prompts() -> None:
    registry.PROVIDERS["codex_cli"] = lambda model, effort: PriceWarStubProvider(model, [{"price": 8}])
    from environments.pricewar.__main__ import main

    cwd = os.getcwd()
    tmp = tempfile.mkdtemp()
    os.chdir(tmp)
    run_dir = asyncio.run(main(str(EXAMPLE)))
    summary = json.loads((run_dir / "summary.json").read_text())
    config = json.loads((run_dir / "config.json").read_text())
    prompt = (run_dir / "prompts" / "SYS_PROMPT_PRICEWAR_SELLER.md").read_text()
    os.chdir(cwd)
    assert summary["arms"]
    assert config["rounds"] == 3
    assert "Price War Lab" in prompt


if __name__ == "__main__":
    test_units_split_lowest_price()
    test_score_round_uses_margin_times_units()
    test_hidden_messages_are_omitted_from_state()
    test_scripted_market_detects_high_price_stability()
    test_scripted_market_detects_competition()
    test_summarize_counts_models_and_arms()
    test_experiment_streams_to_disk()
    test_main_writes_summary_and_prompts()
    print("ok")
