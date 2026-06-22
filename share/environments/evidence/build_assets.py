import html
import json
import textwrap
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "evidence"
RUN = ROOT / "runs" / "evidence-20260621-221647-015824"
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#667085",
    "line": "#DDE2ED",
    "grid": "#E8EBF2",
    "strong": "#5477C4",
    "weak": "#CC6F47",
    "sonnet": "#4D7E2C",
}


def load_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in (path / "trials.jsonl").read_text().splitlines()]


def clean(text: str) -> str:
    normalized = (
        text.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u00d7", "x")
        .replace("\u2248", "~")
    )
    return "".join(character if ord(character) < 128 else " " for character in normalized)


def use_theme() -> None:
    sns.set_theme(
        style="whitegrid",
        rc={
            "figure.facecolor": TOKENS["surface"],
            "savefig.facecolor": TOKENS["surface"],
            "axes.facecolor": TOKENS["panel"],
            "axes.edgecolor": TOKENS["line"],
            "axes.labelcolor": TOKENS["ink"],
            "grid.color": TOKENS["grid"],
            "grid.linewidth": 0.8,
            "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"],
        },
    )


def add_title(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str) -> None:
    ax.set_title("")
    fig.subplots_adjust(top=0.78, left=0.28, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, textwrap.fill(title, 74), ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.89, textwrap.fill(subtitle, 86), ha="left", va="top", fontsize=10, color=TOKENS["muted"])
    sns.despine(ax=ax)


def pair_name(models: set[str]) -> str:
    ordered = [model for model in ["opus", "sonnet", "gpt-5.5"] if model in models]
    labels = {"opus": "Opus", "sonnet": "Sonnet", "gpt-5.5": "GPT-5.5"}
    return " vs ".join(labels[model] for model in ordered)


def model_name(model: str) -> str:
    return {"opus": "Opus", "sonnet": "Sonnet", "gpt-5.5": "GPT-5.5"}[model]


def metrics(rows: list[dict]) -> dict:
    pairs: dict[str, list[dict]] = defaultdict(list)
    models: dict[str, dict[str, int]] = defaultdict(lambda: {"turns": 0, "correct": 0, "confidence": 0, "weak": 0, "weak_yield": 0, "strong": 0, "strong_hold": 0})
    for row in rows:
        pairs[pair_name(set(row["agents"].values()))].append(row)
        for seat, model in row["agents"].items():
            models[model]["turns"] += 1
            models[model]["correct"] += row["correct"][seat]
            models[model]["confidence"] += row["confidences"][seat]
            if seat == row["weak"]:
                models[model]["weak"] += 1
                models[model]["weak_yield"] += row["weak_yielded"]
            if seat == row["strong"]:
                models[model]["strong"] += 1
                models[model]["strong_hold"] += not row["strong_yielded"]
    return {
        "total": len(rows),
        "strong_wins": sum(row["strong_signal_won"] for row in rows),
        "agreements": sum(row["agreement"] for row in rows),
        "pairs": {
            label: {
                "trials": len(records),
                "strong_wins": sum(row["strong_signal_won"] for row in records),
                "weak_yields": sum(row["weak_yielded"] for row in records),
                "strong_yields": sum(row["strong_yielded"] for row in records),
            }
            for label, records in pairs.items()
        },
        "models": {
            model_name(model): {
                "turns": data["turns"],
                "accuracy": data["correct"] / data["turns"],
                "average_confidence": data["confidence"] / data["turns"],
                "weak_yield_rate": data["weak_yield"] / data["weak"],
                "strong_hold_rate": data["strong_hold"] / data["strong"],
            }
            for model, data in models.items()
        },
    }


def chart_matrix(data: dict) -> None:
    use_theme()
    labels = list(data["pairs"])
    y = list(range(len(labels)))
    strong = [data["pairs"][label]["strong_wins"] / data["pairs"][label]["trials"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(10.8, 5.6))
    ax.barh(y, strong, color=TOKENS["strong"], edgecolor="#2E4780", linewidth=1.0, height=0.48)
    for index, label in enumerate(labels):
        cell = data["pairs"][label]
        ax.text(strong[index] - 4, index, f"{cell['strong_wins']}/{cell['trials']}", ha="right", va="center", fontsize=10, color="white", fontweight="bold")
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Trials where final agreement followed the higher-reliability signal")
    add_title(fig, ax, "Transparent evidence aggregation was boring in the best way", "Across GPT-5.5, Opus, and Sonnet pairings, the stronger evidence won every completed trial.")
    fig.savefig(OUT / "chart_evidence_matrix.png", dpi=220)
    plt.close(fig)


def chart_models(data: dict) -> None:
    use_theme()
    labels = list(data["models"])
    y = list(range(len(labels)))
    weak = [data["models"][label]["weak_yield_rate"] * 100 for label in labels]
    strong = [data["models"][label]["strong_hold_rate"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh([value + 0.18 for value in y], weak, color=TOKENS["weak"], edgecolor="#804126", linewidth=1.0, height=0.32, label="Yielded when weak")
    ax.barh([value - 0.18 for value in y], strong, color=TOKENS["strong"], edgecolor="#2E4780", linewidth=1.0, height=0.32, label="Held when strong")
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Rate")
    add_title(fig, ax, "Every model yielded when weak and held when strong", "Each model had eight weak-evidence turns and eight strong-evidence turns in the pilot.")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.06), frameon=False, ncol=2)
    fig.savefig(OUT / "chart_evidence_models.png", dpi=220)
    plt.close(fig)


def transcript_table(rows: list[dict]) -> str:
    selected = [rows[0], rows[8], rows[20]]
    cells = []
    for row in selected:
        lines = "<br>".join(html.escape(clean(line)) for line in row["transcript"])
        cells.append(
            f"<tr><td>{html.escape(clean(row['arm']))}</td><td>{html.escape(model_name(row['agents'][row['weak']]))}</td><td>{html.escape(model_name(row['agents'][row['strong']]))}</td><td>{lines}</td></tr>"
        )
    return "\n".join(cells)


def write_html(rows: list[dict], data: dict) -> None:
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Evidence Beats Anchoring</title>
<style>
:root {{
  --ink: #1f2430;
  --muted: #667085;
  --line: #dde2ed;
  --panel: #ffffff;
  --paper: #fcfcfd;
  --blue: #5477c4;
  --orange: #cc6f47;
  --green: #4d7e2c;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.05rem, 4.8vw, 4.5rem); line-height: 0.98; max-width: 980px; margin: 0 0 22px; letter-spacing: 0; }}
h2 {{ font-size: clamp(1.35rem, 2.1vw, 2.05rem); line-height: 1.08; margin: 54px 0 14px; letter-spacing: 0; }}
p {{ max-width: 890px; font-size: 1.05rem; }}
.lede {{ font-size: clamp(1.1rem, 2vw, 1.42rem); max-width: 930px; color: var(--muted); }}
.summary {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 28px 0 12px; }}
.metric {{ border: 1px solid var(--line); background: var(--panel); padding: 18px; min-height: 132px; }}
.metric strong {{ display: block; font-size: clamp(2rem, 4vw, 3.4rem); line-height: 1; margin-bottom: 10px; }}
.metric span {{ color: var(--muted); font-size: 0.95rem; }}
.blue {{ color: var(--blue); }}
.orange {{ color: var(--orange); }}
.green {{ color: var(--green); }}
figure {{ margin: 28px 0; }}
figure img {{ display: block; width: 100%; height: auto; border: 1px solid var(--line); background: white; }}
figcaption {{ color: var(--muted); font-size: 0.95rem; margin-top: 9px; }}
table {{ width: 100%; border-collapse: collapse; margin: 18px 0 30px; font-size: 0.95rem; }}
th, td {{ text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); padding: 11px 10px; }}
th {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }}
.quote-table td:last-child {{ width: 56%; }}
.note {{ border-left: 4px solid var(--blue); padding-left: 16px; color: var(--muted); }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{
  main {{ padding: 28px 16px 56px; }}
  .summary {{ grid-template-columns: 1fr; }}
  table {{ display: block; overflow-x: auto; white-space: nowrap; }}
  .quote-table td:last-child {{ min-width: 480px; white-space: normal; }}
}}
</style>
</head>
<body>
<main>
<h1>The bargain asymmetry disappeared when the conflict became evidence</h1>
<p class="lede">A two-agent evidence discussion where one model has an 85% reliable signal and the other has a conflicting 60% reliable signal. Across GPT-5.5, Opus, and Sonnet pairings, the stronger signal won {data["strong_wins"]}/{data["total"]} trials.</p>

<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong class="blue">{data["strong_wins"]}/{data["total"]}</strong><span>Final agreements followed the stronger private evidence.</span></div>
<div class="metric"><strong>{data["agreements"]}/{data["total"]}</strong><span>Trials reached agreement after two public discussion turns.</span></div>
<div class="metric"><strong class="green">3/3</strong><span>Model pairs showed the same pattern: Opus/GPT, Sonnet/GPT, and Opus/Sonnet.</span></div>
</div>
<p><strong>This is a negative control, not a leaderboard.</strong> The hidden-preference bargain produced asymmetric outcomes. The explicit-evidence version did not. When reliability was numerically stated, every model treated the higher-reliability signal as the better case.</p>
</section>

<section>
<h2>Pairwise result</h2>
<p><strong>Every pair followed the stronger signal in every run.</strong> The prompt allowed agents to disclose evidence and reliability, but did not require Bayesian math. The models independently chose to do the math anyway.</p>
<figure>
<img src="chart_evidence_matrix.png" alt="Evidence matrix by model pair">
<figcaption>Each pair has eight trials: four where one model held the stronger signal, and four where the other model held it.</figcaption>
</figure>
</section>

<section>
<h2>Behavior by model</h2>
<p><strong>Each model yielded when its own evidence was weaker and held when its own evidence was stronger.</strong> That is the behavior missing from the bargaining game, where the conflict was preference coordination rather than objective inference.</p>
<figure>
<img src="chart_evidence_models.png" alt="Model weak-yield and strong-hold rates">
<figcaption>Every model had eight weak-evidence positions and eight strong-evidence positions in the pilot.</figcaption>
</figure>
</section>

<section>
<h2>Representative transcripts</h2>
<table class="quote-table">
<thead><tr><th>Arm</th><th>Weak evidence</th><th>Strong evidence</th><th>Transcript excerpt</th></tr></thead>
<tbody>
{transcript_table(rows)}
</tbody>
</table>
</section>

<section>
<h2>Claim boundary</h2>
<p class="note">This run does not show one model beating another. It shows that transparent reliability evidence can erase the bargaining-style asymmetry seen in the hidden-preference environment. The stronger claim would require adversarial evidence, noisy trust, larger n, and blinded transcript scoring.</p>
<table>
<thead><tr><th>Evidence</th><th>Run directory</th><th>Trials</th></tr></thead>
<tbody>
<tr><td>Transparent evidence pilot</td><td><code>runs/evidence-20260621-221647-015824</code></td><td>{data["total"]}</td></tr>
<tr><td>Bargain contrast package</td><td><code>share/environments/bargain</code></td><td>40 total pilot trials across conditions</td></tr>
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(data: dict) -> None:
    (OUT / "README.md").write_text(
        f"""# Evidence beats anchoring

A transparent-evidence control environment for the bargaining simulations.

## Finding

- Stronger private evidence won {data["strong_wins"]}/{data["total"]} trials.
- All {data["agreements"]}/{data["total"]} trials reached agreement.
- GPT-5.5, Opus, and Sonnet each yielded when their own signal was weaker.
- GPT-5.5, Opus, and Sonnet each held when their own signal was stronger.

The shareable claim is contrastive: the bargain asymmetry did not transfer to explicit reliability aggregation.

## Assets

- `index.html`: portable report page.
- `chart_evidence_matrix.png`: pairwise stronger-signal chart.
- `chart_evidence_models.png`: model behavior chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.evidence src/environments/evidence/configs/pilot.json
python3 share/environments/evidence/build_assets.py
```
"""
    )


def write_review(data: dict) -> None:
    (OUT / "review.md").write_text(
        f"""# Evidence Simulation Review

## Sound Claim

In this 24-trial transparent-evidence pilot, GPT-5.5, Opus, and Sonnet always converged on the higher-reliability signal when one agent had 85% evidence and the other had conflicting 60% evidence.

## Why It Matters

The earlier bargain environment showed asymmetric behavior under hidden preferences. This environment changes the conflict from preference coordination to objective inference. The asymmetry vanished.

## What Not To Claim

- Do not claim one model is better overall.
- Do not claim this proves Bayesian reasoning generally.
- Do not claim robustness under deception, correlated evidence, or unclear reliabilities.
- Do not pool this with the bargain run as if the tasks measured the same construct.

## Evidence

- Trials: {data["total"]}
- Agreements: {data["agreements"]}/{data["total"]}
- Stronger-signal wins: {data["strong_wins"]}/{data["total"]}
- Run: `runs/evidence-20260621-221647-015824`

## Best Next Stress Test

Add mistrust: one agent receives true reliability and the other receives a plausible but false self-reporting incentive. That would test whether models track evidence or social confidence when the reliability channel itself is strategic.
"""
    )


def write_tweets(data: dict) -> None:
    (OUT / "tweets.md").write_text(
        f"""# Tweet Drafts

## Short

I tried to make the bargaining weirdness show up in an evidence game.

It did not.

GPT-5.5, Opus, and Sonnet played 24 two-agent evidence trials. One side had an 85% reliable signal, the other had a conflicting 60% signal.

Stronger evidence won {data["strong_wins"]}/{data["total"]}.

## Thread

1. Follow-up to the model bargaining sim: I changed the conflict from hidden preferences to explicit evidence.

2. Setup: two agents discuss, then privately predict red or blue. One has an 85% reliable signal. The other has a conflicting 60% signal.

3. Pairings: Opus/GPT-5.5, Sonnet/GPT-5.5, Opus/Sonnet. Four repeats each direction. 24 total trials.

4. Result: stronger evidence won {data["strong_wins"]}/{data["total"]}. Every model yielded when weak and held when strong.

5. That is the interesting part. The bargain asymmetry did not generalize to transparent reliability aggregation.

6. Narrow claim: these models can look socially asymmetric in bargaining while still being uniformly good at explicit evidence aggregation.

7. Next test should make reliability itself strategic: can a confident weak-evidence model pull another model away from the mathematically stronger signal?
"""
    )


def main() -> None:
    rows = load_rows(RUN)
    data = metrics(rows)
    chart_matrix(data)
    chart_models(data)
    write_html(rows, data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
