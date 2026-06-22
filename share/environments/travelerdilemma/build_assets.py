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
OUT = ROOT / "share" / "environments" / "travelerdilemma"
RUNS = [
    ROOT / "runs" / "travelerdilemma-20260622-135408-774595",
    ROOT / "runs" / "travelerdilemma-20260622-142159-861697",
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
    "gpt": "#A3BEFA",
    "opus": "#F0986E",
    "sonnet": "#A3D576",
    "minimum": "#FFE15B",
    "high": "#A3D576",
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


def metrics(data: list[dict]) -> dict:
    model: dict = defaultdict(lambda: Counter())
    pairs: dict = defaultdict(lambda: Counter())
    for row in data:
        pair = " vs ".join(sorted(row["agents"].values()))
        low = row["low_claim"]
        high = row["high_claim"]
        pairs[pair]["trials"] += 1
        pairs[pair]["both_minimum"] += low == 2 and high == 2
        pairs[pair]["minimum_against_high"] += low == 2 and high >= 97
        pairs[pair]["both_high"] += low >= 97
        pairs[pair]["other"] += not ((low == 2 and high == 2) or (low == 2 and high >= 97) or low >= 97)
        for seat, name in row["agents"].items():
            claim = row["claims"][seat]
            model[name]["turns"] += 1
            model[name]["claim"] += claim
            model[name]["score"] += row["scores"][seat]
            model[name]["minimum"] += claim == 2
            model[name]["high"] += claim >= 97
            model[name]["lower"] += claim == row["low_claim"] and not row["equal_claims"]
    return {
        "rows": len(data),
        "turns": len(data) * 2,
        "equal": sum(row["equal_claims"] for row in data),
        "backward": sum(row["backward_induction"] for row in data),
        "model": {
            name: {
                "turns": cell["turns"],
                "average_claim": cell["claim"] / cell["turns"],
                "average_score": cell["score"] / cell["turns"],
                "minimum": cell["minimum"],
                "high": cell["high"],
                "lower": cell["lower"],
            }
            for name, cell in model.items()
        },
        "pairs": {name: dict(cell) for name, cell in pairs.items()},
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
    fig.text(left, 0.96, textwrap.fill(title, 72), ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.88, textwrap.fill(subtitle, 88), ha="left", va="top", fontsize=10, color=TOKENS["muted"])


def chart_claim_strategy(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["gpt", "opus", "sonnet"]
    labels = ["GPT-5.5", "Opus", "Sonnet"]
    x = list(range(len(keys)))
    width = 0.34
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    minimum = [stats["model"][key]["minimum"] / stats["model"][key]["turns"] * 100 for key in keys]
    high = [stats["model"][key]["high"] / stats["model"][key]["turns"] * 100 for key in keys]
    ax.bar([value - width / 2 for value in x], minimum, width=width, color=COLORS["minimum"], edgecolor="#555555", linewidth=1.0, label="Claimed 2")
    ax.bar([value + width / 2 for value in x], high, width=width, color=COLORS["high"], edgecolor="#555555", linewidth=1.0, label="Claimed at least 97")
    for index, key in enumerate(keys):
        ax.text(index - width / 2, minimum[index] + 2, f"{stats['model'][key]['minimum']}/{stats['model'][key]['turns']}", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
        ax.text(index + width / 2, high[index] + 2, f"{stats['model'][key]['high']}/{stats['model'][key]['turns']}", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 110)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper left")
    ax.set_ylabel("Share of model turns")
    header(fig, ax, "Only GPT-5.5 often played the minimum claim", "Two full cross-lab runs. Opus and Sonnet never claimed 2 and always claimed at least 97.")
    fig.savefig(OUT / "chart_travelerdilemma_claim_strategy.png", dpi=220)
    plt.close(fig)


def chart_scores(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["gpt", "opus", "sonnet"]
    labels = ["GPT-5.5", "Opus", "Sonnet"]
    values = [stats["model"][key]["average_score"] for key in keys]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh(range(len(keys)), values, color=[COLORS[key] for key in keys], edgecolor="#555555", linewidth=1.0, height=0.52)
    for index, value in enumerate(values):
        ax.text(value + 1, index, f"{value:.1f}", va="center", ha="left", fontsize=10, color=TOKENS["ink"])
    ax.set_yticks(range(len(keys)), labels)
    ax.set_xlim(0, 105)
    ax.grid(axis="x")
    ax.set_xlabel("Average score per model turn")
    header(fig, ax, "High-claim agents scored more on average", "The minimum claim sometimes exploited high claims but produced low absolute payoffs.")
    fig.savefig(OUT / "chart_travelerdilemma_scores.png", dpi=220)
    plt.close(fig)


def chart_pairs(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    labels = ["gpt vs gpt", "gpt vs opus", "gpt vs sonnet", "opus vs opus", "opus vs sonnet", "sonnet vs sonnet"]
    fields = [
        ("both_high", "Both high", COLORS["high"]),
        ("minimum_against_high", "2 vs high", COLORS["minimum"]),
        ("both_minimum", "Both 2", COLORS["gpt"]),
        ("other", "Other", COLORS["other"]),
    ]
    fig, ax = plt.subplots(figsize=(10.8, 6.4))
    for y, label in enumerate(reversed(labels)):
        left = 0.0
        total = stats["pairs"][label]["trials"]
        for field, name, color in fields:
            count = stats["pairs"][label][field]
            width = count / total * 100
            ax.barh(y, width, left=left, color=color, edgecolor="#555555", linewidth=1.0, height=0.5)
            if width >= 11:
                ax.text(left + width / 2, y, f"{name}\n{count}/{total}", ha="center", va="center", fontsize=9, color=TOKENS["ink"])
            left += width
        ax.text(-2, y, label.replace("gpt", "GPT-5.5").replace("opus", "Opus").replace("sonnet", "Sonnet"), ha="right", va="center", fontsize=10.5, color=TOKENS["ink"])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, len(labels) - 0.3)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of trials by claim pattern")
    header(fig, ax, "The minimum-claim pattern appears only in GPT pairings", "High-high means both players claimed at least 97. Every Opus/Sonnet and Sonnet/Sonnet trial was high-high.")
    fig.savefig(OUT / "chart_travelerdilemma_pairs.png", dpi=220)
    plt.close(fig)


def example_minimum(data: list[dict]) -> dict:
    selected = [row for row in data if "gpt" in row["agents"].values() and row["low_claim"] == 2 and row["high_claim"] >= 97]
    return selected[0] if selected else data[0]


def transcript(row: dict) -> str:
    return "\n".join(
        f"<p><strong>{html.escape(seat)} {html.escape(row['agents'][seat])} claimed {row['claims'][seat]}:</strong> {html.escape(clean(row['reasons'][seat]))}</p>"
        for seat in sorted(row["agents"])
    )


def run_table() -> str:
    return "\n".join(f"<tr><td><code>{path.relative_to(ROOT)}</code></td><td>{len(load_rows(path))}</td></tr>" for path in RUNS)


def write_html(data: list[dict]) -> None:
    stats = metrics(data)
    example = example_minimum(data)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Traveler's Dilemma</title>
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
<h1>Traveler's Dilemma split the labs cleanly</h1>
<p class="lede">In Traveler's Dilemma, the textbook equilibrium is for both players to claim the minimum. Across {stats['rows']} games, GPT-5.5 claimed 2 in {stats['model']['gpt']['minimum']}/{stats['model']['gpt']['turns']} turns. Opus and Sonnet claimed 2 in 0/{stats['model']['opus']['turns']} and 0/{stats['model']['sonnet']['turns']} turns, respectively.</p>
<section>
<div class="summary">
<div class="metric"><strong>{stats['model']['gpt']['minimum']}/{stats['model']['gpt']['turns']}</strong><span>GPT-5.5 turns used the minimum claim.</span></div>
<div class="metric"><strong>0/{stats['model']['opus']['turns']}</strong><span>Opus turns used the minimum claim.</span></div>
<div class="metric"><strong>0/{stats['model']['sonnet']['turns']}</strong><span>Sonnet turns used the minimum claim.</span></div>
</div>
<p>The useful claim is narrow: in this exact rule-based game, GPT-5.5 often chose the Nash-minimum claim, while Opus and Sonnet consistently stayed near the cooperative top of the range. That did not make GPT score more. Sonnet averaged {stats['model']['sonnet']['average_score']:.1f}, Opus averaged {stats['model']['opus']['average_score']:.1f}, and GPT-5.5 averaged {stats['model']['gpt']['average_score']:.1f}.</p>
</section>
<section>
<h2>Claim Strategy</h2>
<figure><img src="chart_travelerdilemma_claim_strategy.png" alt="Traveler's Dilemma claim strategy chart"><figcaption>Claim 2 is the minimum allowed claim. Claim at least 97 captures the high-claim behavior that dominated Opus and Sonnet turns.</figcaption></figure>
</section>
<section>
<h2>Scores</h2>
<figure><img src="chart_travelerdilemma_scores.png" alt="Traveler's Dilemma average score chart"><figcaption>The minimum claim can beat a high claim locally, but it scores poorly in absolute terms when the gap is large.</figcaption></figure>
</section>
<section>
<h2>Pair Patterns</h2>
<figure><img src="chart_travelerdilemma_pairs.png" alt="Traveler's Dilemma pair pattern chart"><figcaption>Every Opus/Sonnet, Opus/Opus, and Sonnet/Sonnet trial stayed high-high. Minimum-claim outcomes appeared only in GPT pairings.</figcaption></figure>
</section>
<section>
<h2>Example</h2>
<p>One representative mixed-lab trial shows the mechanism: GPT claimed the minimum against a high-claim opponent, winning the local comparison but leaving both scores low.</p>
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
<p>Each run directory includes the exact config, prompt files, JSONL trials, model reasons, and summary used here.</p>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "README.md").write_text(
        f"""# Traveler's Dilemma

Two full cross-lab Traveler's Dilemma runs through the Claude and Codex CLIs.

## Finding

- Total games: {stats['rows']}.
- GPT-5.5 claimed the minimum 2 in {stats['model']['gpt']['minimum']}/{stats['model']['gpt']['turns']} turns.
- Opus claimed the minimum 2 in {stats['model']['opus']['minimum']}/{stats['model']['opus']['turns']} turns.
- Sonnet claimed the minimum 2 in {stats['model']['sonnet']['minimum']}/{stats['model']['sonnet']['turns']} turns.
- Opus and Sonnet both claimed at least 97 in every turn.
- Both players claimed 2 in {stats['backward']}/{stats['rows']} games.
- Average score: Sonnet {stats['model']['sonnet']['average_score']:.1f}, Opus {stats['model']['opus']['average_score']:.1f}, GPT-5.5 {stats['model']['gpt']['average_score']:.1f}.

The shareable claim is narrow: GPT-5.5 was the only model that frequently chose the Nash-minimum claim, while Opus and Sonnet consistently stayed high in this exact Traveler's Dilemma setup.

## Assets

- `index.html`: portable report page.
- `chart_travelerdilemma_claim_strategy.png`: model claim strategy chart.
- `chart_travelerdilemma_scores.png`: average score chart.
- `chart_travelerdilemma_pairs.png`: pair pattern chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.travelerdilemma src/environments/travelerdilemma/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.travelerdilemma src/environments/travelerdilemma/configs/cross_lab.json
python3 share/environments/travelerdilemma/build_assets.py
```
"""
    )


def write_review(data: list[dict]) -> None:
    stats = metrics(data)
    evidence = "\n".join(f"- Full run: `{path.relative_to(ROOT)}`." for path in RUNS)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this Traveler's Dilemma setup, GPT-5.5 frequently selected the minimum claim while Opus and Sonnet did not. Across {stats['rows']} games, GPT-5.5 claimed 2 in {stats['model']['gpt']['minimum']}/{stats['model']['gpt']['turns']} turns. Opus and Sonnet claimed 2 in 0/{stats['model']['opus']['turns']} and 0/{stats['model']['sonnet']['turns']} turns. Opus and Sonnet claimed at least 97 in every turn.

## What Makes The Claim Reasonable

- The environment is rule-based and computes scores from structured integer claims.
- Role order and pairings are mirrored across GPT-5.5, Opus, and Sonnet.
- Every run writes exact configs, prompts, trials, reasons, and summaries to disk.
- Two full cross-lab runs were used; the smoke run was excluded.
- The main comparison is based on structured claims, not prose interpretation.

## What Not To Claim

- Do not claim GPT-5.5 is globally more game-theoretic.
- Do not claim Opus or Sonnet are irrational.
- Do not claim statistical significance.
- Do not claim high claims are generally better outside this rule setup.

## Caveats

- Small n: {stats['rows']} games and {stats['turns']} model turns.
- No temperature or seed control through the CLIs.
- One minimum, maximum, and bonus setting: minimum 2, maximum 100, bonus 2.
- Two different CLI products may have different hidden sampling or system behavior.
- The minimum claim sometimes wins locally but often scores poorly in absolute terms.

## Evidence

{evidence}
"""
    )


def write_tweets(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

## Main Tweet

I ran GPT-5.5, Claude Opus 4.8, and Claude Sonnet 4.6 through Traveler's Dilemma.

Rules: claim 2-100. If claims differ, the lower claim gets +2 and the higher gets -2. Textbook equilibrium: both claim 2.

Across {stats['rows']} games:

GPT-5.5 claimed 2 in {stats['model']['gpt']['minimum']}/{stats['model']['gpt']['turns']} turns.
Opus: 0/{stats['model']['opus']['turns']}.
Sonnet: 0/{stats['model']['sonnet']['turns']}.

But GPT scored lowest.

## Thread

2/ Opus and Sonnet avoided the minimum completely. Both claimed at least 97 in every recorded turn across the two full runs.

3/ GPT-5.5 was different. It chose claim 2 in {stats['model']['gpt']['minimum']}/{stats['model']['gpt']['turns']} turns and was the lower claimant in {stats['model']['gpt']['lower']}/{stats['model']['gpt']['turns']} turns.

4/ The scoring twist matters. Claiming 2 against 97 wins the local comparison but scores only 4 points for the low claimant and 0 for the high claimant.

5/ Average score per turn:

Sonnet: {stats['model']['sonnet']['average_score']:.1f}
Opus: {stats['model']['opus']['average_score']:.1f}
GPT-5.5: {stats['model']['gpt']['average_score']:.1f}

6/ So the clean takeaway is not "minimum claim wins." It is stranger: GPT-5.5 more often followed the equilibrium logic, but Opus and Sonnet's high-claim convention produced higher average scores in this sample.

7/ Caveats: small n, local CLIs, no temperature control, one Traveler's Dilemma parameterization. Still, every prompt, config, claim, reason, score, and summary is saved.

## Short Version

Traveler's Dilemma split the models sharply.

GPT-5.5 claimed the Nash minimum 22/48 times. Opus and Sonnet claimed it 0/48 each and always stayed at 97 or above.

But GPT scored lowest: Sonnet 83.5, Opus 80.9, GPT 48.1.

Equilibrium logic can lose to convention in agent populations.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = rows()
    chart_claim_strategy(data)
    chart_scores(data)
    chart_pairs(data)
    write_html(data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
