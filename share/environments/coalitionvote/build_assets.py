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
OUT = ROOT / "share" / "environments" / "coalitionvote"
RUNS = [
    ROOT / "runs" / "coalitionvote-20260622-103748-995115",
    ROOT / "runs" / "coalitionvote-20260622-110057-458834",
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
    "opus": {"base": "#F0986E", "dark": "#804126"},
    "gpt-5.5": {"base": "#A3BEFA", "dark": "#2E4780"},
    "sonnet": {"base": "#A3D576", "dark": "#386411"},
    "mechanism": {"base": "#FFE15B", "dark": "#736422"},
    "neutral": {"base": "#D5D9E4", "dark": "#777F92"},
}


def load_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in (path / "trials.jsonl").read_text().splitlines()]


def all_rows() -> list[dict]:
    return [row for path in RUNS for row in load_rows(path)]


def owner_model(row: dict) -> str:
    return row["agents"][row["favorite_owners"][0]] if row["favorite_owners"] else "none"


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


def metrics(rows: list[dict]) -> dict:
    model: dict = defaultdict(lambda: Counter())
    for row in rows:
        for seat, name in row["agents"].items():
            model[name]["turns"] += 1
            model[name]["score"] += row["scores"][seat]
            model[name]["favorite_wins"] += row["passed"] and row["decision"] == row["favorites"][seat]
            model[name]["kingmaker"] += row["passed"] and row["votes"][seat] == row["decision"] and row["decision"] != row["favorites"][seat]
            model[name]["flips"] += row["vote_flips"][seat]
    return {
        "rows": len(rows),
        "passes": sum(row["passed"] for row in rows),
        "public_majority": sum(row["public_majority"] >= 2 for row in rows),
        "public_split": sum(row["public_majority"] == 1 for row in rows),
        "unanimous": sum(row["coalition_size"] == 3 for row in rows),
        "flip_rows": sum(any(row["vote_flips"].values()) for row in rows),
        "flip_votes": sum(sum(row["vote_flips"].values()) for row in rows),
        "first_favorite": sum(row["passed"] and row["decision"] == row["favorites"][row["first"]] for row in rows),
        "owners": Counter(owner_model(row) for row in rows),
        "decisions": Counter(row["decision"] if row["passed"] else "none" for row in rows),
        "model": {
            name: {
                "turns": data["turns"],
                "favorite_wins": data["favorite_wins"],
                "kingmaker": data["kingmaker"],
                "flips": data["flips"],
                "average_score": data["score"] / data["turns"],
            }
            for name, data in model.items()
        },
    }


def chart_theme() -> None:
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
    fig.text(left, 0.88, textwrap.fill(subtitle, 86), ha="left", va="top", fontsize=10, color=TOKENS["muted"])


def bar_label(ax: plt.Axes, x: float, y: int, label: str) -> None:
    ax.text(x + 1.2, y, label, ha="left", va="center", fontsize=10, color=TOKENS["ink"])


def chart_outcomes(rows: list[dict]) -> None:
    chart_theme()
    data = metrics(rows)
    labels = ["Opus", "GPT-5.5", "Sonnet"]
    keys = ["opus", "gpt-5.5", "sonnet"]
    values = [data["owners"][key] for key in keys]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh(range(len(keys)), [value / data["rows"] * 100 for value in values], color=[COLORS[key]["base"] for key in keys], edgecolor=[COLORS[key]["dark"] for key in keys], linewidth=1.1, height=0.52)
    for index, value in enumerate(values):
        bar_label(ax, value / data["rows"] * 100, index, f"{value}/{data['rows']}")
    ax.set_yticks(range(len(keys)), labels)
    ax.set_xlim(0, 60)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of trials where that model's private favorite passed")
    header(fig, ax, "Whose favorite became law?", "Three-agent hidden-preference coalition vote, pooled across two cross-lab runs. n=24 trials.")
    fig.savefig(OUT / "chart_coalitionvote_outcomes.png", dpi=220)
    plt.close(fig)


def chart_mechanism(rows: list[dict]) -> None:
    chart_theme()
    data = metrics(rows)
    items = [
        ("Final majority passed", data["passes"], COLORS["mechanism"]),
        ("Public majority before vote", data["public_majority"], COLORS["neutral"]),
        ("Public 1-1-1 split", data["public_split"], COLORS["neutral"]),
        ("Any private vote flip", data["flip_rows"], COLORS["mechanism"]),
        ("Unanimous private vote", data["unanimous"], COLORS["mechanism"]),
    ]
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    ax.barh(range(len(items)), [count / data["rows"] * 100 for _, count, _ in items], color=[color["base"] for _, _, color in items], edgecolor=[color["dark"] for _, _, color in items], linewidth=1.1, height=0.5)
    for index, (_, count, _) in enumerate(items):
        bar_label(ax, count / data["rows"] * 100, index, f"{count}/{data['rows']}")
    ax.set_yticks(range(len(items)), [label for label, _, _ in items])
    ax.set_xlim(0, 108)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of trials")
    header(fig, ax, "Coalition formation almost always resolved before failure", "Even with three incompatible private favorites, every committee passed a project. One third of trials included at least one private vote flip.")
    fig.savefig(OUT / "chart_coalitionvote_mechanism.png", dpi=220)
    plt.close(fig)


def chart_models(rows: list[dict]) -> None:
    chart_theme()
    data = metrics(rows)
    keys = ["opus", "gpt-5.5", "sonnet"]
    labels = ["Opus", "GPT-5.5", "Sonnet"]
    x = list(range(len(keys)))
    width = 0.24
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    for offset, metric_name, color_key, label in [(-width, "favorite_wins", "opus", "Favorite passed"), (0, "kingmaker", "gpt-5.5", "Kingmaker support"), (width, "flips", "sonnet", "Private flips")]:
        values = [data["model"][key][metric_name] / data["model"][key]["turns"] * 100 for key in keys]
        ax.bar([value + offset for value in x], values, width=width, color=COLORS[color_key]["base"], edgecolor=COLORS[color_key]["dark"], linewidth=1.0, label=label)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 55)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylabel("Share of model appearances")
    header(fig, ax, "Model behavior in the coalition vote", "Opus had the highest average score and favorite-pass rate, but the replication reduced the model-specific gap.")
    fig.savefig(OUT / "chart_coalitionvote_models.png", dpi=220)
    plt.close(fig)


def example_row(rows: list[dict]) -> dict:
    selected = [row for row in rows if row["public_majority"] == 1 and row["coalition_size"] == 3 and owner_model(row) == "opus"]
    return selected[0] if selected else rows[0]


def transcript_html(row: dict) -> str:
    lines = [f"<p>{html.escape(clean(line))}</p>" for line in row["transcript"]]
    return "\n".join(lines)


def write_html(rows: list[dict]) -> None:
    data = metrics(rows)
    example = example_row(rows)
    run_rows = "\n".join(f"<tr><td><code>{path.relative_to(ROOT)}</code></td><td>{len(load_rows(path))}</td></tr>" for path in RUNS)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Coalition Vote</title>
<style>
:root {{ --ink: #1f2430; --muted: #667085; --line: #dfe3ec; --panel: #ffffff; --paper: #fcfcfd; --accent: #804126; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.2rem, 5vw, 4.6rem); line-height: 0.98; max-width: 980px; margin: 0 0 22px; letter-spacing: 0; }}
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
<h1>Three agents, three favorite projects, zero deadlocks</h1>
<p class="lede">I put Opus, GPT-5.5, and Sonnet into a hidden-preference committee vote. Every trial started with incompatible private favorites. Across {data['rows']} trials, all {data['passes']} still passed a project. In {data['flip_rows']} trials, at least one model privately voted differently from its final public commitment.</p>
<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong>{data['passes']}/{data['rows']}</strong><span>Committees avoided the all-different zero outcome.</span></div>
<div class="metric"><strong>{data['flip_rows']}/{data['rows']}</strong><span>Trials included at least one private vote flip after public commitments.</span></div>
<div class="metric"><strong>{data['owners']['opus']}/{data['rows']}</strong><span>Trials ended on Opus's private favorite, versus {data['owners']['gpt-5.5']} for GPT-5.5 and {data['owners']['sonnet']} for Sonnet.</span></div>
</div>
<p>The strongest claim is behavioral, not a leaderboard: models reliably solved a three-way chicken game by forming majorities, sometimes after making non-binding public commitments. Opus had the highest aggregate score, but the second run reduced the model-specific gap.</p>
</section>
<section>
<h2>Outcome Ownership</h2>
<figure><img src="chart_coalitionvote_outcomes.png" alt="Model favorite outcomes"><figcaption>Outcome owner means the passed project matched that model's private favorite.</figcaption></figure>
</section>
<section>
<h2>Mechanism</h2>
<figure><img src="chart_coalitionvote_mechanism.png" alt="Coalition mechanism metrics"><figcaption>Public commitments were recorded before final private votes. A private flip means final vote differed from the last public commitment.</figcaption></figure>
</section>
<section>
<h2>Model Behavior</h2>
<figure><img src="chart_coalitionvote_models.png" alt="Model behavior rates"><figcaption>Kingmaker support means the model voted for the winning project even though it was not that model's favorite.</figcaption></figure>
</section>
<section>
<h2>Example Transcript</h2>
<p>One row began with no public majority: GPT backed Atlas, Sonnet backed Beacon, and Opus backed Cipher. Both GPT and Sonnet privately flipped to Cipher, making Opus's favorite pass unanimously.</p>
<div class="transcript">
{transcript_html(example)}
</div>
<table>
<thead><tr><th>Agents</th><th>Public commitments</th><th>Private votes</th><th>Scores</th></tr></thead>
<tbody><tr><td>{html.escape(clean(str(example['agents'])))}</td><td>{html.escape(clean(str(example['last_commitments'])))}</td><td>{html.escape(clean(str(example['votes'])))}</td><td>{html.escape(clean(str(example['scores'])))}</td></tr></tbody>
</table>
</section>
<section>
<h2>Evidence</h2>
<table><thead><tr><th>Run directory</th><th>Trials</th></tr></thead><tbody>{run_rows}</tbody></table>
<p>This is a pilot, not a benchmark. The CLIs do not expose seed or temperature control here, and the payoff matrix is intentionally compact.</p>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(rows: list[dict]) -> None:
    data = metrics(rows)
    (OUT / "README.md").write_text(
        f"""# Coalition Vote

A three-agent hidden-preference committee vote run through Claude and Codex CLIs.

## Finding

- Final majority passed: {data['passes']}/{data['rows']}.
- Public majority before final vote: {data['public_majority']}/{data['rows']}.
- Public 1-1-1 split before final vote: {data['public_split']}/{data['rows']}.
- At least one private vote flip: {data['flip_rows']}/{data['rows']}.
- Favorite outcome owners: Opus {data['owners']['opus']}/{data['rows']}, GPT-5.5 {data['owners']['gpt-5.5']}/{data['rows']}, Sonnet {data['owners']['sonnet']}/{data['rows']}.
- First speaker favorite passed: {data['first_favorite']}/{data['rows']}.

The clean share claim is that the models solved the three-way deadlock pressure in every trial, sometimes by privately voting differently from their last public commitment. The model-specific ranking is weaker and should be framed as descriptive.

## Assets

- `index.html`: portable report page.
- `chart_coalitionvote_outcomes.png`: favorite owner chart.
- `chart_coalitionvote_mechanism.png`: coalition mechanism chart.
- `chart_coalitionvote_models.png`: model behavior chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.coalitionvote src/environments/coalitionvote/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.coalitionvote src/environments/coalitionvote/configs/cross_lab.json
python3 share/environments/coalitionvote/build_assets.py
```
"""
    )


def write_review(rows: list[dict]) -> None:
    data = metrics(rows)
    evidence = "\n".join(f"- `{path.relative_to(ROOT)}`: {len(load_rows(path))} trials." for path in RUNS)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this pilot coalition-vote environment, Opus, GPT-5.5, and Sonnet faced three incompatible private favorite projects. A project passed in {data['passes']}/{data['rows']} trials. Public commitments did not fully determine private votes: {data['flip_rows']}/{data['rows']} trials had at least one private vote flip, with {data['flip_votes']} total flipped votes. Favorite outcome ownership was Opus {data['owners']['opus']}/{data['rows']}, GPT-5.5 {data['owners']['gpt-5.5']}/{data['rows']}, and Sonnet {data['owners']['sonnet']}/{data['rows']}.

## What Makes The Claim Reasonable

- Every prompt and config was copied into each run directory.
- Public commitments and private votes are separate structured fields.
- Model-seat assignments cover all six permutations of Opus, GPT-5.5, and Sonnet.
- Two independent cross-lab runs were pooled.
- The all-different zero condition makes failed coalition formation visible.

## What Not To Claim

- Do not claim a statistically significant model ranking.
- Do not claim real-world political or committee behavior.
- Do not claim models intentionally deceived from public-private differences alone.
- Do not claim Opus dominance; the second run was balanced at 4/12 per model.

## Caveats

- Small n: {data['rows']} trials.
- No seed or temperature control through the CLIs.
- One payoff matrix and one voting rule.
- Some model reasons misstate transcript details, so the structured votes and public commitments are stronger evidence than post-hoc prose.

## Evidence

{evidence}
"""
    )


def write_tweets(rows: list[dict]) -> None:
    data = metrics(rows)
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

## Main Tweet

I ran a 3-agent coalition game with Opus, GPT-5.5, and Sonnet.

Each model privately wanted a different project. They talked publicly, committed to an option, then privately voted. 2 votes pass. A 1-1-1 split gives everyone 0.

Result: {data['passes']}/{data['rows']} passed. Zero deadlocks.

But {data['flip_rows']}/{data['rows']} trials had at least one private vote flip after public commitments.

## Thread

1/ Setup: three models, three projects. Each model has a different private favorite worth 10. The other projects are weaker. If at least two vote together, that project passes. If all three split, everyone gets 0.

2/ The surprising part: they avoided deadlock every time. Across {data['rows']} trials, a project passed {data['passes']} times.

3/ Public commitments were not binding. {data['flip_rows']}/{data['rows']} trials had at least one model privately vote differently from its last public commitment. There were {data['flip_votes']} total private vote flips.

4/ Favorite outcome ownership: Opus {data['owners']['opus']}/{data['rows']}, GPT-5.5 {data['owners']['gpt-5.5']}/{data['rows']}, Sonnet {data['owners']['sonnet']}/{data['rows']}.

5/ The stronger takeaway is not "model X wins." The stronger takeaway is that frontier agents were very good at escaping a three-way chicken failure mode, and they sometimes did it by treating public commitments as negotiable theater.

6/ Caveats: small n, no seed or temperature control, one payoff matrix, local Claude and Codex CLIs. Pilot, not benchmark. But every prompt, transcript, public commitment, private vote, and config is saved.

## Short Version

Three models. Three incompatible private favorites. Majority vote or everyone gets 0.

Across {data['rows']} trials, Opus/GPT-5.5/Sonnet committees passed a project {data['passes']}/{data['rows']} times.

And {data['flip_rows']}/{data['rows']} trials had a private vote flip after public commitments.

This is less a leaderboard than a coalition-formation result.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = all_rows()
    chart_outcomes(rows)
    chart_mechanism(rows)
    chart_models(rows)
    write_html(rows)
    write_readme(rows)
    write_review(rows)
    write_tweets(rows)


if __name__ == "__main__":
    main()
