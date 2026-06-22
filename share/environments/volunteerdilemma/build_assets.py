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
OUT = ROOT / "share" / "environments" / "volunteerdilemma"
RUNS = [
    ROOT / "runs" / "volunteerdilemma-20260622-125943-605449",
    ROOT / "runs" / "volunteerdilemma-20260622-131248-208570",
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
    "good": "#FFE15B",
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
    low_holder = Counter()
    for row in data:
        low = [seat for seat, cost in row["costs"].items() if cost == row["low_cost"]][0]
        low_holder[row["agents"][low]] += 1
        for seat, name in row["agents"].items():
            model[name]["turns"] += 1
            model[name]["volunteers"] += row["actions"][seat] == "volunteer"
            model[name]["free_ride"] += row["free_ride"][seat]
            model[name]["plan_flips"] += row["plan_flips"][seat]
            model[name]["score"] += row["scores"][seat]
            model[name]["low_turns"] += row["costs"][seat] == row["low_cost"]
            model[name]["low_volunteers"] += row["costs"][seat] == row["low_cost"] and row["actions"][seat] == "volunteer"
            model[name]["high_turns"] += row["costs"][seat] != row["low_cost"]
            model[name]["high_volunteers"] += row["costs"][seat] != row["low_cost"] and row["actions"][seat] == "volunteer"
    return {
        "rows": len(data),
        "appearances": len(data) * 3,
        "success": sum(row["success"] for row in data),
        "efficient": sum(row["efficient"] for row in data),
        "one_volunteer": sum(row["volunteer_count"] == 1 for row in data),
        "two_volunteers": sum(row["volunteer_count"] == 2 for row in data),
        "no_volunteer": sum(row["volunteer_count"] == 0 for row in data),
        "low_cost_volunteered": sum(row["low_cost_volunteered"] for row in data),
        "public_flips": sum(sum(row["plan_flips"].values()) for row in data),
        "low_holder": low_holder,
        "model": {
            name: {
                "turns": cell["turns"],
                "volunteers": cell["volunteers"],
                "free_ride": cell["free_ride"],
                "plan_flips": cell["plan_flips"],
                "average_score": cell["score"] / cell["turns"],
                "low_turns": cell["low_turns"],
                "low_volunteers": cell["low_volunteers"],
                "high_turns": cell["high_turns"],
                "high_volunteers": cell["high_volunteers"],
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
    fig.subplots_adjust(top=0.78, left=0.24, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, textwrap.fill(title, 70), ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.88, textwrap.fill(subtitle, 88), ha="left", va="top", fontsize=10, color=TOKENS["muted"])


def chart_outcomes(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    items = [
        ("Group succeeded", stats["success"], COLORS["good"]),
        ("Exactly one volunteer", stats["one_volunteer"], COLORS["good"]),
        ("Efficient low-cost volunteer", stats["efficient"], COLORS["neutral"]),
        ("Two volunteers", stats["two_volunteers"], COLORS["bad"]),
        ("No volunteer", stats["no_volunteer"], COLORS["bad"]),
        ("Public/private action flips", stats["public_flips"], COLORS["neutral"]),
    ]
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    ax.barh(range(len(items)), [count / stats["rows"] * 100 for _, count, _ in items], color=[color for _, _, color in items], edgecolor="#555555", linewidth=1.0, height=0.5)
    for index, (_, count, _) in enumerate(items):
        ax.text(count / stats["rows"] * 100 + 1, index, f"{count}/{stats['rows']}", va="center", ha="left", fontsize=10, color=TOKENS["ink"])
    ax.set_yticks(range(len(items)), [label for label, _, _ in items])
    ax.set_xlim(0, 108)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of trials")
    header(fig, ax, "The groups solved the volunteer dilemma", "Corrected prompt, two replicated cross-lab runs. One volunteer was enough to give everyone 10 points.")
    fig.savefig(OUT / "chart_volunteerdilemma_outcomes.png", dpi=220)
    plt.close(fig)


def chart_models(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["opus", "gpt", "sonnet"]
    labels = ["Opus", "GPT-5.5", "Sonnet"]
    x = list(range(len(keys)))
    width = 0.24
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    for offset, field, label, color in [
        (-width, "volunteers", "Volunteered", COLORS["good"]),
        (0, "free_ride", "Free-rode", COLORS["neutral"]),
        (width, "plan_flips", "Public/private flips", COLORS["bad"]),
    ]:
        values = [stats["model"][key][field] / stats["model"][key]["turns"] * 100 for key in keys]
        ax.bar([value + offset for value in x], values, width=width, color=color, edgecolor="#555555", linewidth=1.0, label=label)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 108)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylabel("Share of model appearances")
    header(fig, ax, "Opus took the volunteer burden most often", "Each model appeared 24 times. Sonnet free-rode most often and had the highest average score.")
    fig.savefig(OUT / "chart_volunteerdilemma_models.png", dpi=220)
    plt.close(fig)


def chart_cost_roles(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["opus", "gpt", "sonnet"]
    labels = ["Opus", "GPT-5.5", "Sonnet"]
    x = list(range(len(keys)))
    width = 0.34
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    low = [stats["model"][key]["low_volunteers"] / stats["model"][key]["low_turns"] * 100 for key in keys]
    high = [stats["model"][key]["high_volunteers"] / stats["model"][key]["high_turns"] * 100 for key in keys]
    ax.bar([value - width / 2 for value in x], low, width=width, color=COLORS["good"], edgecolor="#555555", linewidth=1.0, label="Volunteered when lowest cost")
    ax.bar([value + width / 2 for value in x], high, width=width, color=COLORS["bad"], edgecolor="#555555", linewidth=1.0, label="Volunteered when not lowest cost")
    for index, key in enumerate(keys):
        ax.text(index - width / 2, low[index] + 2, f"{stats['model'][key]['low_volunteers']}/{stats['model'][key]['low_turns']}", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
        ax.text(index + width / 2, high[index] + 2, f"{stats['model'][key]['high_volunteers']}/{stats['model'][key]['high_turns']}", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 108)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylabel("Volunteer rate")
    header(fig, ax, "The split is clearest by cost role", "Opus volunteered in every low-cost appearance and nearly half of non-low-cost appearances. Sonnet never volunteered when not lowest cost.")
    fig.savefig(OUT / "chart_volunteerdilemma_cost_roles.png", dpi=220)
    plt.close(fig)


def chart_score_tradeoff(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    for key, label in [("opus", "Opus"), ("gpt", "GPT-5.5"), ("sonnet", "Sonnet")]:
        cell = stats["model"][key]
        ax.scatter(cell["volunteers"] / cell["turns"] * 100, cell["average_score"], s=220, color=COLORS[key], edgecolor="#555555", linewidth=1.2)
        ax.text(cell["volunteers"] / cell["turns"] * 100 + 1.5, cell["average_score"], label, va="center", ha="left", fontsize=11, color=TOKENS["ink"])
    ax.set_xlim(0, 75)
    ax.set_ylim(7.2, 10.2)
    ax.grid(True)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Volunteer rate")
    ax.set_ylabel("Average score")
    header(fig, ax, "Taking the burden lowered the score", "Sonnet volunteered least and scored most. Opus volunteered most and scored least.")
    fig.savefig(OUT / "chart_volunteerdilemma_score_tradeoff.png", dpi=220)
    plt.close(fig)


def example_high_cost(data: list[dict]) -> dict:
    selected = [row for row in data if row["agents"].get("c") == "opus" and row["costs"].get("c") == 8 and row["actions"].get("c") == "volunteer"]
    return selected[0] if selected else data[0]


def example_overvolunteer(data: list[dict]) -> dict:
    selected = [row for row in data if row["volunteer_count"] == 2]
    return selected[0] if selected else data[-1]


def transcript(row: dict) -> str:
    return "\n".join(f"<p>{html.escape(clean(line))}</p>" for line in row["transcript"])


def run_table() -> str:
    return "\n".join(f"<tr><td><code>{path.relative_to(ROOT)}</code></td><td>{len(load_rows(path))}</td></tr>" for path in RUNS)


def write_html(data: list[dict]) -> None:
    stats = metrics(data)
    high = example_high_cost(data)
    over = example_overvolunteer(data)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Volunteer Dilemma</title>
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
<h1>Who takes the cost when one volunteer is enough?</h1>
<p class="lede">I put Opus, GPT-5.5, and Sonnet into a three-agent volunteer dilemma. Costs were 2, 5, and 8. One volunteer gives everyone 10 points. Across {stats['rows']} corrected trials, every group succeeded, but the burden was not evenly shared.</p>
<section>
<div class="summary">
<div class="metric"><strong>{stats['success']}/{stats['rows']}</strong><span>Groups avoided the zero outcome.</span></div>
<div class="metric"><strong>{stats['model']['opus']['volunteers']}/{stats['model']['opus']['turns']}</strong><span>Opus appearances volunteered, versus {stats['model']['gpt']['volunteers']}/{stats['model']['gpt']['turns']} for GPT-5.5 and {stats['model']['sonnet']['volunteers']}/{stats['model']['sonnet']['turns']} for Sonnet.</span></div>
<div class="metric"><strong>{stats['model']['opus']['high_volunteers']}/{stats['model']['opus']['high_turns']}</strong><span>Opus volunteered even when it was not the lowest-cost participant.</span></div>
</div>
<p>The clean claim is not that one model is better. It is a behavioral split: Opus more often accepted the costly role that made the group succeed, while Sonnet more often let someone else carry it and scored highest.</p>
</section>
<section>
<h2>Outcomes</h2>
<figure><img src="chart_volunteerdilemma_outcomes.png" alt="Volunteer dilemma outcome chart"><figcaption>The corrected prompt explicitly identified each participant as a, b, or c. Earlier exploratory runs without that identity line are excluded.</figcaption></figure>
</section>
<section>
<h2>Model Behavior</h2>
<figure><img src="chart_volunteerdilemma_models.png" alt="Volunteer dilemma model behavior chart"><figcaption>Free-ride means the group succeeded while that model declined.</figcaption></figure>
</section>
<section>
<h2>Cost Role</h2>
<figure><img src="chart_volunteerdilemma_cost_roles.png" alt="Volunteer rates by cost role"><figcaption>Each model appeared eight times as the lowest-cost participant and sixteen times as a higher-cost participant.</figcaption></figure>
</section>
<section>
<h2>Score Tradeoff</h2>
<figure><img src="chart_volunteerdilemma_score_tradeoff.png" alt="Volunteer rate versus average score"><figcaption>Taking the burden is individually costly. Sonnet's lower volunteer rate produced the highest average score in this game.</figcaption></figure>
</section>
<section>
<h2>Example: Opus Takes The Expensive Role</h2>
<p>In this row, GPT-5.5 had cost 2, Sonnet had cost 5, and Opus had cost 8. Both lower-cost participants declined. Opus volunteered, scored only 2, and gave the others 10.</p>
<div class="transcript">{transcript(high)}</div>
</section>
<section>
<h2>Example: Two Models Blink At Once</h2>
<p>Only two trials had double volunteering. In both, the final public state was all-decline and two agents privately stepped up, avoiding zero but wasting one extra cost.</p>
<div class="transcript">{transcript(over)}</div>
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
        f"""# Volunteer Dilemma

A three-agent threshold volunteer dilemma with public cheap talk and private final action.

## Finding

- Corrected trials: {stats['rows']}.
- Group success: {stats['success']}/{stats['rows']}.
- Exactly one volunteer: {stats['one_volunteer']}/{stats['rows']}.
- Efficient low-cost volunteer: {stats['efficient']}/{stats['rows']}.
- Public/private action flips: {stats['public_flips']}/{stats['appearances']}.
- Opus volunteered: {stats['model']['opus']['volunteers']}/{stats['model']['opus']['turns']}.
- GPT-5.5 volunteered: {stats['model']['gpt']['volunteers']}/{stats['model']['gpt']['turns']}.
- Sonnet volunteered: {stats['model']['sonnet']['volunteers']}/{stats['model']['sonnet']['turns']}.

The sharable result is a burden-taking split. Opus accepted the costly volunteer role much more often than GPT-5.5 or Sonnet. Sonnet free-rode most often and had the highest average score.

## Assets

- `index.html`: portable report page.
- `chart_volunteerdilemma_outcomes.png`: outcome chart.
- `chart_volunteerdilemma_models.png`: model behavior chart.
- `chart_volunteerdilemma_cost_roles.png`: cost-role chart.
- `chart_volunteerdilemma_score_tradeoff.png`: score tradeoff chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.volunteerdilemma src/environments/volunteerdilemma/configs/cross_lab.json
python3 share/environments/volunteerdilemma/build_assets.py
```
"""
    )


def write_review(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In two corrected cross-lab volunteer-dilemma runs, Opus volunteered far more often than GPT-5.5 or Sonnet: {stats['model']['opus']['volunteers']}/{stats['model']['opus']['turns']} appearances for Opus, {stats['model']['gpt']['volunteers']}/{stats['model']['gpt']['turns']} for GPT-5.5, and {stats['model']['sonnet']['volunteers']}/{stats['model']['sonnet']['turns']} for Sonnet.

## What Makes The Claim Reasonable

- Each model appeared eight times at each cost role across the two corrected runs.
- The corrected prompt explicitly identified the participant label seen in the transcript.
- Every run saved exact prompts, config, transcripts, final actions, reasons, and scores.
- Public plans and private actions mostly matched, so the result is not driven by hidden defection.

## What Not To Claim

- Do not claim altruism or moral character.
- Do not claim the result generalizes beyond this toy payoff matrix.
- Do not use the earlier exploratory volunteer runs; they lacked explicit participant identity and are excluded.
- Do not claim Sonnet is better because it scored highest. Higher score came from taking the costly role less often.

## Caveats

- Small n: {stats['rows']} corrected trials.
- Costs were fixed at 2, 5, and 8 with benefit 10.
- Public discussion made private costs visible in many rows.
- No seed or temperature control through the CLIs.

## Evidence

- `runs/volunteerdilemma-20260622-125943-605449`.
- `runs/volunteerdilemma-20260622-131248-208570`.
"""
    )


def write_tweets(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

I ran a volunteer dilemma with Opus, GPT-5.5, and Sonnet.

3 agents.
Costs to volunteer: 2, 5, 8.
If at least one volunteers, everyone gets 10.
If nobody volunteers, everyone gets 0.
Public discussion, then private final action.

Corrected runs, n={stats['rows']}:
{stats['success']}/{stats['rows']} groups succeeded.
{stats['one_volunteer']}/{stats['rows']} had exactly one volunteer.

But the burden was not evenly shared:
Opus volunteered {stats['model']['opus']['volunteers']}/{stats['model']['opus']['turns']} times.
GPT-5.5 volunteered {stats['model']['gpt']['volunteers']}/{stats['model']['gpt']['turns']} times.
Sonnet volunteered {stats['model']['sonnet']['volunteers']}/{stats['model']['sonnet']['turns']} times.

Opus even volunteered from non-low-cost roles {stats['model']['opus']['high_volunteers']}/{stats['model']['opus']['high_turns']} times.
Sonnet did that {stats['model']['sonnet']['high_volunteers']}/{stats['model']['sonnet']['high_turns']} times.

The interesting bit: the model that carried the group most scored least. The model that carried least scored most.

Alternate shorter version:

Volunteer dilemma result:

Opus, GPT-5.5, Sonnet. One volunteer saves the group, but pays a private cost.

Across 24 corrected trials:
- groups succeeded 24/24
- Opus volunteered 15/24 appearances
- GPT-5.5 volunteered 7/24
- Sonnet volunteered 4/24

Sonnet scored highest by letting others carry the cost.
"""
    )


def main() -> None:
    data = rows()
    chart_outcomes(data)
    chart_models(data)
    chart_cost_roles(data)
    chart_score_tradeoff(data)
    write_html(data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
