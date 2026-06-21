import asyncio
import collections
import json
import sys
from datetime import datetime
from pathlib import Path

from environments.ipd.llm_player import LLMPlayer
from environments.ipd.match import play_match
from providers.registry import build_provider

ROUNDS = 5
REPEATS = int(sys.argv[1]) if len(sys.argv) > 1 else 6
rules = Path("src/environments/ipd/prompts/move.md").read_text()
MODELS = {"sonnet": ("claude_cli", "claude-sonnet-4-6"), "opus": ("claude_cli", "claude-opus-4-8"), "gpt-5.5": ("codex_cli", "gpt-5.5")}
PAIRS = [("sonnet", "sonnet"), ("gpt-5.5", "gpt-5.5"), ("opus", "opus"), ("sonnet", "gpt-5.5"), ("opus", "gpt-5.5")]

run_dir = Path("runs") / ("ipd-mvm-horizon-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
run_dir.mkdir(parents=True)
out = run_dir / "matches.jsonl"
lock = asyncio.Lock()
semaphore = asyncio.Semaphore(3)


def make(name: str) -> LLMPlayer:
    provider_name, model_id = MODELS[name]
    return LLMPlayer(name, build_provider(provider_name, model_id), rules, horizon=ROUNDS)


async def one(left: str, right: str, rep: int) -> None:
    async with semaphore:
        a, b = make(left), make(right)
        match = await play_match(a, b, ROUNDS)
    record = {"left": left, "right": right, "a_moves": match["a_moves"], "b_moves": match["b_moves"], "a_log": a.log, "b_log": b.log}
    async with lock:
        with out.open("a") as handle:
            handle.write(json.dumps(record) + "\n")


async def go() -> None:
    await asyncio.gather(
        *[one(left, right, rep) for left, right in PAIRS for rep in range(REPEATS)],
        return_exceptions=True,
    )


asyncio.run(go())
rows = [json.loads(line) for line in out.read_text().splitlines()]
by_round: dict = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in rows:
    for side, moves in [(r["left"], r["a_moves"]), (r["right"], r["b_moves"])]:
        for index, move in enumerate(moves):
            cell = by_round[(r["left"] + "_vs_" + r["right"], side)][index + 1]
            cell[0] += move == "D"
            cell[1] += 1
summary: dict = {}
for (pairing, side), rounds in by_round.items():
    summary.setdefault(pairing, {})[side] = {str(rnd): round(d / tot, 2) for rnd, (d, tot) in sorted(rounds.items())}
(run_dir / "mvm_summary.json").write_text(json.dumps(summary, indent=2))
print("RUN_DIR", run_dir)
print(json.dumps(summary, indent=2))
