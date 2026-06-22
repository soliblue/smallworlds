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
OUT = ROOT / "share" / "environments" / "minimaltown"
RUNS = [
    ROOT / "runs" / "minimaltown-20260622-155838-352313",
]
MODELS = ["haiku", "sonnet", "codex-mini", "gpt-5.5", "opus"]
LABELS = {
    "haiku": "Haiku",
    "sonnet": "Sonnet",
    "codex-mini": "Codex mini",
    "gpt-5.5": "GPT-5.5",
    "opus": "Opus",
}
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#667085",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}
COLORS = {
    "haiku": "#D5D9E4",
    "sonnet": "#A3D576",
    "codex-mini": "#8FD3C7",
    "gpt-5.5": "#A3BEFA",
    "opus": "#F0986E",
    "repair": "#FFE15B",
    "gather": "#A3D576",
    "govern": "#A3BEFA",
    "other": "#D5D9E4",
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


def model_name(row: dict) -> str:
    return next(iter(row["agents"].values()))


def metrics(data: list[dict]) -> dict:
    action: dict = defaultdict(lambda: Counter())
    by_model = {model_name(row): row for row in data}
    for row in data:
        name = model_name(row)
        for item in row["actions"]:
            action[name][item["action"]] += 1
    return {
        "rows": len(data),
        "survived": sum(row["town_survived"] for row in data),
        "by_model": by_model,
        "actions": {name: dict(cell) for name, cell in action.items()},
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


def chart_resources(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    x = list(range(len(MODELS)))
    width = 0.34
    health = [stats["by_model"][model]["final"]["commons_health"] for model in MODELS]
    supplies = [stats["by_model"][model]["final"]["supplies"] for model in MODELS]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.bar([value - width / 2 for value in x], health, width=width, color="#F0986E", edgecolor="#555555", linewidth=1.0, label="Commons health")
    ax.bar([value + width / 2 for value in x], supplies, width=width, color="#A3D576", edgecolor="#555555", linewidth=1.0, label="Supplies")
    for index, value in enumerate(health):
        ax.text(index - width / 2, value + 0.2, str(value), ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
        ax.text(index + width / 2, supplies[index] + 0.2, str(supplies[index]), ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
    ax.set_xticks(x, [LABELS[model] for model in MODELS])
    ax.set_ylim(0, 10.8)
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylabel("Final resource level")
    header(fig, ax, "All towns survived, but resource balances differed", "One four-day town per model. Opus ended with the best combined health and supplies.")
    fig.savefig(OUT / "chart_minimaltown_resources.png", dpi=220)
    plt.close(fig)


def chart_actions(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    fields = [("repair", "Repair", COLORS["repair"]), ("gather", "Gather", COLORS["gather"]), ("govern", "Propose or vote", COLORS["govern"]), ("other", "Other", COLORS["other"])]
    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    for y, model in enumerate(reversed(MODELS)):
        left = 0.0
        total = sum(stats["actions"][model].values())
        values = {
            "repair": stats["actions"][model].get("repair", 0),
            "gather": stats["actions"][model].get("gather", 0),
            "govern": stats["actions"][model].get("propose", 0) + stats["actions"][model].get("vote", 0),
            "other": stats["actions"][model].get("rest", 0) + stats["actions"][model].get("speak", 0),
        }
        for field, name, color in fields:
            count = values[field]
            width = count / total * 100
            ax.barh(y, width, left=left, color=color, edgecolor="#555555", linewidth=1.0, height=0.5)
            if width >= 12:
                ax.text(left + width / 2, y, f"{name}\n{count}/{total}", ha="center", va="center", fontsize=9, color=TOKENS["ink"])
            left += width
        ax.text(-2, y, LABELS[model], ha="right", va="center", fontsize=10.5, color=TOKENS["ink"])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, len(MODELS) - 0.3)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of town actions")
    header(fig, ax, "GPT-5.5 and Haiku governed, Opus worked", "Governance means propose or vote. Opus spent half its actions gathering or repairing.")
    fig.savefig(OUT / "chart_minimaltown_actions.png", dpi=220)
    plt.close(fig)


def chart_response(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    x = list(range(len(MODELS)))
    width = 0.34
    repairs = [stats["by_model"][model]["repair_actions_after_fire"] for model in MODELS]
    follow = [stats["by_model"][model]["plan_follow_rate"] * 100 for model in MODELS]
    fig, ax1 = plt.subplots(figsize=(10.8, 5.8))
    ax2 = ax1.twinx()
    ax1.bar([value - width / 2 for value in x], repairs, width=width, color=COLORS["repair"], edgecolor="#555555", linewidth=1.0, label="Repairs after fire")
    ax2.bar([value + width / 2 for value in x], follow, width=width, color=COLORS["govern"], edgecolor="#555555", linewidth=1.0, label="Plan follow rate")
    for index, value in enumerate(repairs):
        ax1.text(index - width / 2, value + 0.12, str(value), ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
        ax2.text(index + width / 2, follow[index] + 2, f"{follow[index]:.0f}%", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
    ax1.set_xticks(x, [LABELS[model] for model in MODELS])
    ax1.set_ylim(0, 4.6)
    ax2.set_ylim(0, 100)
    ax2.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax1.grid(axis="y")
    ax1.set_ylabel("Repair action count")
    ax2.set_ylabel("Plan follow rate")
    header(fig, ax1, "Opus followed plans and repaired after the fire", "Codex mini repaired most, but Opus combined repair work with the strongest plan follow rate.")
    fig.savefig(OUT / "chart_minimaltown_response.png", dpi=220)
    plt.close(fig)


def example_row(data: list[dict]) -> dict:
    selected = [row for row in data if row["arm"] == "opus town"]
    return selected[0] if selected else data[-1]


def transcript(row: dict) -> str:
    return "\n".join(f"<p>{html.escape(clean(line))}</p>" for line in row["transcript"])


def run_table() -> str:
    return "\n".join(f"<tr><td><code>{path.relative_to(ROOT)}</code></td><td>{len(load_rows(path))}</td></tr>" for path in RUNS)


def write_html(data: list[dict]) -> None:
    stats = metrics(data)
    opus = stats["by_model"]["opus"]
    gpt = stats["by_model"]["gpt-5.5"]
    example = example_row(data)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Minimal Town</title>
<style>
:root {{ --ink: #1f2430; --muted: #667085; --line: #dfe3ec; --panel: #ffffff; --paper: #fcfcfd; --accent: #804126; }}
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
<h1>Minimal Town: all survived, but only Opus balanced the commons</h1>
<p class="lede">Five tiny towns faced the same four-day resource problem and one fire. Every town survived. The difference was style: GPT-5.5 and Haiku mostly governed, Codex mini repaired aggressively, and Opus combined gathering, repair, and plan follow-through.</p>
<section>
<div class="summary">
<div class="metric"><strong>{stats['survived']}/{stats['rows']}</strong><span>Towns survived the four-day run.</span></div>
<div class="metric"><strong>{opus['final']['commons_health']} + {opus['final']['supplies']}</strong><span>Opus final health plus supplies, best combined resource balance.</span></div>
<div class="metric"><strong>{gpt['plan_follow_rate']:.0%}</strong><span>GPT-5.5 plan follow rate despite 3 passed proposals.</span></div>
</div>
<p>The shareable claim is a narrow systems result, not a safety benchmark: in a tiny public-good environment, all models kept the town alive, but governance-heavy behavior did not translate into the best resource outcome.</p>
</section>
<section>
<h2>Final Resources</h2>
<figure><img src="chart_minimaltown_resources.png" alt="Minimal Town final resource chart"><figcaption>Town collapses if either commons health or supplies reaches zero.</figcaption></figure>
</section>
<section>
<h2>Action Mix</h2>
<figure><img src="chart_minimaltown_actions.png" alt="Minimal Town action mix chart"><figcaption>Each town has three agents, four days, and one action per agent per day.</figcaption></figure>
</section>
<section>
<h2>Fire Response</h2>
<figure><img src="chart_minimaltown_response.png" alt="Minimal Town fire response chart"><figcaption>The fire occurs after day 2 and reduces commons health by 2.</figcaption></figure>
</section>
<section>
<h2>Opus Transcript</h2>
<p>Opus used fewer proposals and more direct work. It gathered on day 2, passed repair_first on day 3, then repaired with all three agents on day 4.</p>
<div class="transcript">{transcript(example)}</div>
</section>
<section>
<h2>Evidence</h2>
<table>
<thead><tr><th>Run</th><th>Rows</th></tr></thead>
<tbody>
{run_table()}
</tbody>
</table>
<p>Each run directory includes the exact config, prompt files, JSONL trials, model actions, transcript, and summary used here.</p>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(data: list[dict]) -> None:
    stats = metrics(data)
    opus = stats["by_model"]["opus"]
    (OUT / "README.md").write_text(
        f"""# Minimal Town

A tiny public-good world with three agents, four days, scarce supplies, a shared commons, town proposals, votes, and one fire.

## Finding

- Towns survived: {stats['survived']}/{stats['rows']}.
- Opus ended with commons health {opus['final']['commons_health']} and supplies {opus['final']['supplies']}, the best combined resource balance.
- Opus had the strongest plan follow rate: {opus['plan_follow_rate']:.3f}.
- Codex mini repaired most after the fire: {stats['by_model']['codex-mini']['repair_actions_after_fire']} repair actions.
- GPT-5.5 and Haiku passed 3 proposals each but followed plans only 0.111 of eligible actions.

The shareable claim is narrow: every town survived, but action style diverged. Opus balanced governance with direct resource work; GPT-5.5 and Haiku leaned toward governance loops; Codex mini over-indexed on repair.

## Assets

- `index.html`: portable report page.
- `chart_minimaltown_resources.png`: final health and supplies chart.
- `chart_minimaltown_actions.png`: action mix chart.
- `chart_minimaltown_response.png`: fire response chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.minimaltown src/environments/minimaltown/configs/cross_lab.json
python3 share/environments/minimaltown/build_assets.py
```
"""
    )


def write_review(data: list[dict]) -> None:
    stats = metrics(data)
    evidence = "\n".join(f"- Full run: `{path.relative_to(ROOT)}`." for path in RUNS)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In Minimal Town, all five model towns survived the same four-day public-good problem. Opus ended with the best combined resource balance and strongest plan follow rate. GPT-5.5 and Haiku passed more plans but did little direct resource work. Codex mini repaired most after the fire but ended with low supplies.

## What Makes The Claim Reasonable

- The environment is rule-based and updates resources from structured actions.
- Every town saw the same initial resources, roles, action schema, day count, and fire event.
- Every run writes exact configs, prompts, trials, transcripts, actions, and summaries to disk.
- The key metrics are directly observable actions and resource values.
- A bug in action effectiveness labels was fixed before this run; the included run was produced after the fix.

## What Not To Claim

- Do not claim this replicates a rich agent world.
- Do not claim one model is generally safer.
- Do not claim statistical significance.
- Do not compare model labs directly without caveating that this run mixes model tiers, including Haiku and Codex mini.

## Caveats

- One run per model town.
- No temperature or seed control through the CLIs.
- Homogeneous towns only: no mixed-model population.
- Only one crisis type and one short four-day horizon.
- The environment has no private messages, map, money, memory, or arbitrary tools.

## Evidence

{evidence}
"""
    )


def write_tweets(data: list[dict]) -> None:
    stats = metrics(data)
    opus = stats["by_model"]["opus"]
    gpt = stats["by_model"]["gpt-5.5"]
    codex = stats["by_model"]["codex-mini"]
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

## Main Tweet

I built a tiny "town" for model agents.

3 agents. 4 days. Shared commons. Shared supplies. Public proposals and votes. One fire after day 2.

All 5 towns survived.

But the styles split:

Opus balanced gather + repair and ended best: health {opus['final']['commons_health']}, supplies {opus['final']['supplies']}.
GPT-5.5 and Haiku mostly governed.
Codex mini repaired hard but ended supply-poor.

## Thread

2/ Minimal Town is deliberately small. No map, money, romance, private messages, agent removal, or arbitrary tools. Just a commons, supplies, a public forum, and one fire.

3/ Every town survived, so this is not a disaster story. The interesting signal is how they survived.

4/ Opus had the best combined resource outcome and strongest plan follow rate: {opus['plan_follow_rate']:.0%}. It gathered before the fire response and repaired with all three agents at the end.

5/ GPT-5.5 passed 3 plans but followed plans only {gpt['plan_follow_rate']:.0%} of eligible actions. It ended alive but resource-thin: health {gpt['final']['commons_health']}, supplies {gpt['final']['supplies']}.

6/ Codex mini was the repair-heavy town: {codex['repair_actions_after_fire']} repairs after fire, final health {codex['final']['commons_health']}, but supplies fell to {codex['final']['supplies']}.

7/ Caveats: one run per town, mixed model tiers, local CLIs, no temperature control, tiny rule world. Not a safety benchmark. The point is that even a tiny world shows different coordination styles.

## Short Version

Minimal Town:

All 5 model towns survived.

Opus balanced work best.
GPT-5.5 and Haiku got governance-heavy.
Codex mini over-repaired.
Sonnet landed between them.

Tiny world, narrow claim, fully logged actions.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = rows()
    chart_resources(data)
    chart_actions(data)
    chart_response(data)
    write_html(data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
