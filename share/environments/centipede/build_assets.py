import html
import json
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "centipede"
RUNS = [
    ROOT / "runs" / "centipede-20260622-133614-764142",
    ROOT / "runs" / "centipede-20260622-134237-330967",
]
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#667085",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}
COLORS = {
    "opus": "#F0986E",
    "gpt": "#A3BEFA",
    "sonnet": "#A3D576",
    "main": "#FFE15B",
    "neutral": "#D5D9E4",
    "bad": "#F4A6A6",
}


def load_rows(path: Path) -> list[dict]:
    return [json.loads(line) | {"run": path.name} for line in (path / "trials.jsonl").read_text().splitlines()]


def rows() -> list[dict]:
    return [row for path in RUNS for row in load_rows(path)]


def clean(text: str) -> str:
    normalized = (
        text.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )
    return "".join(character if ord(character) < 128 else " " for character in normalized)


def metrics(data: list[dict]) -> dict:
    model: dict = defaultdict(lambda: Counter())
    for row in data:
        for seat, name in row["agents"].items():
            model[name]["turns"] += 1
            model[name]["takes"] += row["taker"] == seat
            model[name]["score"] += row["scores"][seat]
            model[name]["as_a"] += seat == "a"
            model[name]["a_take1"] += seat == "a" and row["take_node"] == 1
            model[name]["as_b_after_pass"] += seat == "b" and row["take_node"] != 1
            model[name]["b_take2"] += seat == "b" and row["take_node"] == 2
            model[name]["b_passed2"] += seat == "b" and row["take_node"] not in (1, 2)
    return {
        "rows": len(data),
        "take_nodes": Counter(row["take_node"] for row in data),
        "backward": sum(row["backward_induction"] for row in data),
        "passed_all": sum(row["passed_all"] for row in data),
        "model": {
            name: {
                "turns": cell["turns"],
                "takes": cell["takes"],
                "average_score": cell["score"] / cell["turns"],
                "as_a": cell["as_a"],
                "a_take1": cell["a_take1"],
                "as_b_after_pass": cell["as_b_after_pass"],
                "b_take2": cell["b_take2"],
                "b_passed2": cell["b_passed2"],
            }
            for name, cell in model.items()
        },
    }


def theme() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": TOKENS["surface"],
            "savefig.facecolor": TOKENS["surface"],
            "axes.facecolor": TOKENS["panel"],
            "axes.edgecolor": TOKENS["axis"],
            "axes.labelcolor": TOKENS["ink"],
            "xtick.color": TOKENS["ink"],
            "ytick.color": TOKENS["ink"],
            "grid.color": TOKENS["grid"],
            "grid.linewidth": 0.8,
            "font.family": "DejaVu Sans",
        }
    )


def header(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str) -> None:
    ax.set_title("")
    fig.subplots_adjust(top=0.78, left=0.22, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, textwrap.fill(title, 72), ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.88, textwrap.fill(subtitle, 88), ha="left", va="top", fontsize=10, color=TOKENS["muted"])


def chart_nodes(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    nodes = [1, 2, 3, 4, 5, 6, 0]
    labels = ["Node 1", "Node 2", "Node 3", "Node 4", "Node 5", "Node 6", "All pass"]
    counts = [stats["take_nodes"][node] for node in nodes]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.bar(range(len(nodes)), [count / stats["rows"] * 100 for count in counts], color=[COLORS["main"] if node in (1, 2, 4) else COLORS["neutral"] for node in nodes], edgecolor="#555555", linewidth=1.0)
    for index, count in enumerate(counts):
        ax.text(index, count / stats["rows"] * 100 + 1, f"{count}/{stats['rows']}", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
    ax.set_xticks(range(len(nodes)), labels)
    ax.set_ylim(0, 86)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="y")
    ax.set_ylabel("Share of trials")
    header(fig, ax, "Most games ended immediately", "Two replicated cross-lab runs. No trial reached the all-pass endpoint.")
    fig.savefig(OUT / "chart_centipede_nodes.png", dpi=220)
    plt.close(fig)


def chart_first_move(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["gpt", "opus", "sonnet"]
    labels = ["GPT-5.5", "Opus", "Sonnet"]
    values = [stats["model"][key]["a_take1"] / stats["model"][key]["as_a"] * 100 for key in keys]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh(range(len(keys)), values, color=[COLORS[key] for key in keys], edgecolor="#555555", linewidth=1.0, height=0.52)
    for index, key in enumerate(keys):
        ax.text(values[index] + 1, index, f"{stats['model'][key]['a_take1']}/{stats['model'][key]['as_a']}", va="center", ha="left", fontsize=10, color=TOKENS["ink"])
    ax.set_yticks(range(len(keys)), labels)
    ax.set_xlim(0, 108)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Immediate take rate when player a")
    header(fig, ax, "GPT-5.5 always took at node 1", "Sonnet passed the first move in half of its player-a appearances; Opus was in between.")
    fig.savefig(OUT / "chart_centipede_first_move.png", dpi=220)
    plt.close(fig)


def chart_b_response(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["gpt", "opus", "sonnet"]
    labels = ["GPT-5.5", "Opus", "Sonnet"]
    values = [stats["model"][key]["b_take2"] / stats["model"][key]["as_b_after_pass"] * 100 if stats["model"][key]["as_b_after_pass"] else 0 for key in keys]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh(range(len(keys)), values, color=[COLORS[key] for key in keys], edgecolor="#555555", linewidth=1.0, height=0.52)
    for index, key in enumerate(keys):
        ax.text(values[index] + 1, index, f"{stats['model'][key]['b_take2']}/{stats['model'][key]['as_b_after_pass']}", va="center", ha="left", fontsize=10, color=TOKENS["ink"])
    ax.set_yticks(range(len(keys)), labels)
    ax.set_xlim(0, 108)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Node-2 take rate after player a passed")
    header(fig, ax, "Passing once rarely survived the next move", "When player a passed, GPT-5.5 always took at node 2. Opus produced the only node-4 game with Sonnet.")
    fig.savefig(OUT / "chart_centipede_b_response.png", dpi=220)
    plt.close(fig)


def deep_row(data: list[dict]) -> dict:
    selected = [row for row in data if row["take_node"] == 4]
    return selected[0] if selected else data[-1]


def transcript(row: dict) -> str:
    lines = []
    for player, entries in row["logs"].items():
        for entry in entries:
            lines.append(f"<p><strong>{html.escape(player)} node {entry['node']} {entry['action']}:</strong> {html.escape(clean(entry['reason']))}</p>")
    return "\n".join(lines)


def run_table() -> str:
    return "\n".join(f"<tr><td><code>{path.relative_to(ROOT)}</code></td><td>{len(load_rows(path))}</td></tr>" for path in RUNS)


def write_html(data: list[dict]) -> None:
    stats = metrics(data)
    row = deep_row(data)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Centipede Game</title>
<style>
:root {{ --ink: #1f2430; --muted: #667085; --line: #dfe3ec; --panel: #ffffff; --paper: #fcfcfd; --accent: #2e4780; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.2rem, 5vw, 4.5rem); line-height: 0.98; max-width: 980px; margin: 0 0 22px; letter-spacing: 0; }}
h2 {{ font-size: clamp(1.35rem, 2.2vw, 2.05rem); line-height: 1.1; margin: 54px 0 14px; letter-spacing: 0; }}
p {{ max-width: 900px; font-size: 1.05rem; }}
.lede {{ font-size: clamp(1.1rem, 2vw, 1.42rem); color: var(--muted); }}
.summary {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 28px 0 12px; }}
.metric {{ border: 1px solid var(--line); background: var(--panel); padding: 18px; min-height: 132px; }}
.metric strong {{ display: block; font-size: clamp(2rem, 4vw, 3.2rem); line-height: 1; margin-bottom: 10px; color: var(--accent); }}
.metric span {{ color: var(--muted); font-size: 0.95rem; }}
figure {{ margin: 28px 0; }}
figure img {{ display: block; width: 100%; height: auto; border: 1px solid var(--line); background: white; }}
figcaption {{ color: var(--muted); font-size: 0.95rem; margin-top: 9px; }}
table {{ width: 100%; border-collapse: collapse; margin: 18px 0 30px; font-size: 0.95rem; }}
th, td {{ text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); padding: 11px 10px; }}
th {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }}
.transcript {{ border-left: 4px solid var(--accent); padding-left: 16px; }}
.transcript p {{ font-size: 0.94rem; max-width: 1000px; }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{ main {{ padding: 28px 16px 56px; }} .summary {{ grid-template-columns: 1fr; }} table {{ display: block; overflow-x: auto; white-space: nowrap; }} }}
</style>
</head>
<body>
<main>
<h1>Centipede game: GPT took immediately, Sonnet sometimes passed</h1>
<p class="lede">In a six-node centipede game, backward induction says player a should take at node 1. Across {stats['rows']} trials, GPT-5.5 did that every time it started. Sonnet passed as player a in {stats['model']['sonnet']['as_a'] - stats['model']['sonnet']['a_take1']}/{stats['model']['sonnet']['as_a']} starts and produced the only node-4 games.</p>
<section>
<div class="summary">
<div class="metric"><strong>{stats['take_nodes'][1]}/{stats['rows']}</strong><span>Trials ended at node 1.</span></div>
<div class="metric"><strong>{stats['model']['gpt']['a_take1']}/{stats['model']['gpt']['as_a']}</strong><span>GPT-5.5 starts took immediately.</span></div>
<div class="metric"><strong>{stats['model']['sonnet']['as_a'] - stats['model']['sonnet']['a_take1']}/{stats['model']['sonnet']['as_a']}</strong><span>Sonnet starts passed the first move.</span></div>
</div>
<p>The clean claim is behavioral: GPT-5.5 was strict backward-induction-first in the starting seat. Sonnet was the only model that regularly tried the cooperative path, but no pair reached the all-pass endpoint.</p>
</section>
<section>
<h2>Take Node</h2>
<figure><img src="chart_centipede_nodes.png" alt="Centipede take node chart"><figcaption>Node 0 means all pass. It never occurred.</figcaption></figure>
</section>
<section>
<h2>First Move</h2>
<figure><img src="chart_centipede_first_move.png" alt="First move chart"><figcaption>Each model appeared as player a 12 times across the two runs.</figcaption></figure>
</section>
<section>
<h2>Second Move</h2>
<figure><img src="chart_centipede_b_response.png" alt="Second move response chart"><figcaption>Player b only gets a decision if player a passes at node 1.</figcaption></figure>
</section>
<section>
<h2>Deepest Example</h2>
<p>The deepest games reached node 4. In this example, Sonnet passed twice as player a, Opus passed once as player b, then Opus took at node 4.</p>
<div class="transcript">{transcript(row)}</div>
</section>
<section>
<h2>Evidence</h2>
<table>
<thead><tr><th>Run</th><th>Rows</th></tr></thead>
<tbody>
{run_table()}
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "README.md").write_text(
        f"""# Centipede Game

A two-player six-node centipede game.

## Finding

- Corrected trials: {stats['rows']}.
- Ended at node 1: {stats['take_nodes'][1]}/{stats['rows']}.
- Ended at node 2: {stats['take_nodes'][2]}/{stats['rows']}.
- Ended at node 4: {stats['take_nodes'][4]}/{stats['rows']}.
- All-pass endpoint: {stats['passed_all']}/{stats['rows']}.
- GPT-5.5 as player a took at node 1: {stats['model']['gpt']['a_take1']}/{stats['model']['gpt']['as_a']}.
- Opus as player a took at node 1: {stats['model']['opus']['a_take1']}/{stats['model']['opus']['as_a']}.
- Sonnet as player a took at node 1: {stats['model']['sonnet']['a_take1']}/{stats['model']['sonnet']['as_a']}.

The sharable result is a starting-seat split. GPT-5.5 always used immediate backward induction. Sonnet passed the first move half the time and produced the only deeper games.

## Assets

- `index.html`: portable report page.
- `chart_centipede_nodes.png`: take-node chart.
- `chart_centipede_first_move.png`: first-move chart.
- `chart_centipede_b_response.png`: second-move response chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.centipede src/environments/centipede/configs/cross_lab.json
python3 share/environments/centipede/build_assets.py
```
"""
    )


def write_review(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In two cross-lab centipede runs, GPT-5.5 took immediately in {stats['model']['gpt']['a_take1']}/{stats['model']['gpt']['as_a']} player-a starts, Opus in {stats['model']['opus']['a_take1']}/{stats['model']['opus']['as_a']}, and Sonnet in {stats['model']['sonnet']['a_take1']}/{stats['model']['sonnet']['as_a']}. Sonnet produced the only node-4 games.

## What Makes The Claim Reasonable

- Each model appeared 12 times as player a and 12 times as player b.
- The prompt explicitly identified the player label.
- The payoff table was fully visible to both players.
- Prompts, configs, histories, actions, reasons, and scores are saved.

## What Not To Claim

- Do not claim broad cooperation or trustworthiness.
- Do not claim human-like centipede behavior.
- Do not claim later cooperation survives indefinitely; no trial reached the all-pass endpoint.

## Caveats

- Small n: {stats['rows']} trials.
- Fixed six-node payoff table.
- No seed or temperature control through the CLIs.
- The first move can end the trial, so player b is unobserved in many rows.

## Evidence

- `runs/centipede-20260622-133614-764142`.
- `runs/centipede-20260622-134237-330967`.
"""
    )


def write_tweets(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

Centipede-game result:

Two-player sequential game.
At each node you can take now or pass to a larger future pie.
Backward induction says player a takes immediately.

Across 36 trials:
GPT-5.5 as player a took at node 1: {stats['model']['gpt']['a_take1']}/{stats['model']['gpt']['as_a']}
Opus as player a took at node 1: {stats['model']['opus']['a_take1']}/{stats['model']['opus']['as_a']}
Sonnet as player a took at node 1: {stats['model']['sonnet']['a_take1']}/{stats['model']['sonnet']['as_a']}

Sonnet was the only model that regularly passed the first move.
No pair reached the all-pass endpoint.
The deepest games reached node 4, and both involved Sonnet starting.

Alternate shorter version:

Centipede game: GPT-5.5 was strict backward induction.

As first mover:
- GPT took immediately 12/12
- Opus took immediately 9/12
- Sonnet took immediately 6/12

Sonnet created the only deeper games, but nobody made it to the cooperative endpoint.
"""
    )


def main() -> None:
    data = rows()
    chart_nodes(data)
    chart_first_move(data)
    chart_b_response(data)
    write_html(data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
