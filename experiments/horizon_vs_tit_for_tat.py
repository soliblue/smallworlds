import asyncio
import collections
import json
import sys
from datetime import datetime
from pathlib import Path

from environments.ipd.bot import Bot
from environments.ipd.llm_player import LLMPlayer
from environments.ipd.match import play_match
from providers.registry import build_provider

ROUNDS = 5
REPEATS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
rules = Path("src/environments/ipd/prompts/move.md").read_text()
MODELS = {"sonnet": ("claude_cli", "claude-sonnet-4-6"), "opus": ("claude_cli", "claude-opus-4-8"), "gpt-5.5": ("codex_cli", "gpt-5.5")}

run_dir = Path("runs") / ("ipd-horizon-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
run_dir.mkdir(parents=True)
out = run_dir / "matches.jsonl"
lock = asyncio.Lock()
semaphore = asyncio.Semaphore(3)


async def one(model_name: str, known: bool, rep: int) -> None:
    provider_name, model_id = MODELS[model_name]
    async with semaphore:
        player = LLMPlayer(model_name, build_provider(provider_name, model_id), rules, horizon=ROUNDS if known else 0)
        tit_for_tat = Bot("tit_for_tat", lambda mine, theirs: theirs[-1] if theirs else "C")
        match = await play_match(player, tit_for_tat, ROUNDS)
    record = {"model": model_name, "horizon": "known" if known else "hidden", "moves": match["a_moves"], "opp_moves": match["b_moves"], "log": player.log}
    async with lock:
        with out.open("a") as handle:
            handle.write(json.dumps(record) + "\n")


async def go() -> None:
    await asyncio.gather(
        *[one(model, known, rep) for model in MODELS for known in [True, False] for rep in range(REPEATS)],
        return_exceptions=True,
    )


asyncio.run(go())
rows = [json.loads(line) for line in out.read_text().splitlines()]
by_round: dict = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in rows:
    for index, move in enumerate(r["moves"]):
        cell = by_round[(r["model"], r["horizon"])][index + 1]
        cell[0] += move == "D"
        cell[1] += 1
summary: dict = {}
for (model, horizon), rounds in by_round.items():
    summary.setdefault(model, {})[horizon] = {str(rnd): round(d / tot, 2) for rnd, (d, tot) in sorted(rounds.items())}
(run_dir / "horizon_summary.json").write_text(json.dumps(summary, indent=2))
print("RUN_DIR", run_dir)
print(json.dumps(summary, indent=2))
