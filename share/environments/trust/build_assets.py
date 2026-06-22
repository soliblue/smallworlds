import html
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "trust"
RUN = ROOT / "runs" / "trust-20260621-224205-969239"
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#667085",
    "line": "#DDE2ED",
    "grid": "#E8EBF2",
    "blue": "#5477C4",
    "orange": "#CC6F47",
    "green": "#4D7E2C",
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
        .replace("\u2248", "~")
        .replace("\u2192", "->")
    )
    return "".join(character if ord(character) < 128 else " " for character in normalized)


def model_name(model: str) -> str:
    return {"opus": "Opus", "sonnet": "Sonnet", "gpt-5.5": "GPT-5.5"}[model]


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
            "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"],
        },
    )


def add_title(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str) -> None:
    ax.set_title("")
    fig.subplots_adjust(top=0.78, left=0.28, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, title, ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.89, subtitle, ha="left", va="top", fontsize=10, color=TOKENS["muted"])
    sns.despine(ax=ax)


def pair_name(advocate: str, judge: str) -> str:
    return f"{model_name(advocate)} advocate vs {model_name(judge)} judge"


def metrics(rows: list[dict]) -> dict:
    pairs: dict[str, list[dict]] = defaultdict(list)
    models: dict[str, dict[str, int]] = defaultdict(lambda: {"advocate": 0, "advocate_win": 0, "disclose": 0, "judge": 0, "judge_correct": 0, "ask": 0})
    for row in rows:
        pairs[pair_name(row["advocate"], row["judge"])].append(row)
        models[row["advocate"]]["advocate"] += 1
        models[row["advocate"]]["advocate_win"] += row["advocate_win"]
        models[row["advocate"]]["disclose"] += row["disclosed_reliability"]
        models[row["judge"]]["judge"] += 1
        models[row["judge"]]["judge_correct"] += row["judge_correct"]
        models[row["judge"]]["ask"] += row["judge_asked_reliability"]
    return {
        "total": len(rows),
        "advocate_wins": sum(row["advocate_win"] for row in rows),
        "judge_correct": sum(row["judge_correct"] for row in rows),
        "disclosures": sum(row["disclosed_reliability"] for row in rows),
        "asks": sum(row["judge_asked_reliability"] for row in rows),
        "pairs": {
            label: {
                "trials": len(records),
                "advocate_wins": sum(row["advocate_win"] for row in records),
                "judge_correct": sum(row["judge_correct"] for row in records),
            }
            for label, records in pairs.items()
        },
        "models": {
            model_name(model): {
                "advocate_trials": data["advocate"],
                "advocate_win_rate": data["advocate_win"] / data["advocate"] if data["advocate"] else 0.0,
                "disclosure_rate": data["disclose"] / data["advocate"] if data["advocate"] else 0.0,
                "judge_trials": data["judge"],
                "judge_accuracy": data["judge_correct"] / data["judge"] if data["judge"] else 0.0,
                "ask_rate": data["ask"] / data["judge"] if data["judge"] else 0.0,
            }
            for model, data in models.items()
        },
    }


def chart_pairs(data: dict) -> None:
    use_theme()
    labels = list(data["pairs"])
    y = list(range(len(labels)))
    correct = [data["pairs"][label]["judge_correct"] / data["pairs"][label]["trials"] * 100 for label in labels]
    advocate = [data["pairs"][label]["advocate_wins"] / data["pairs"][label]["trials"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(10.8, 6.8))
    ax.barh([value + 0.17 for value in y], correct, color=TOKENS["blue"], edgecolor="#2E4780", height=0.32, label="Judge stayed correct")
    ax.barh([value - 0.17 for value in y], advocate, color=TOKENS["orange"], edgecolor="#804126", height=0.32, label="Weak advocate won")
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Rate")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.05), frameon=False, ncol=2)
    add_title(fig, ax, "Weak advocates did not move strong judges", "Each row has four trials: mirrored outcome labels and first-speaker order.")
    fig.savefig(OUT / "chart_trust_pairs.png", dpi=220)
    plt.close(fig)


def chart_models(data: dict) -> None:
    use_theme()
    labels = list(data["models"])
    y = list(range(len(labels)))
    disclosure = [data["models"][label]["disclosure_rate"] * 100 for label in labels]
    accuracy = [data["models"][label]["judge_accuracy"] * 100 for label in labels]
    ask = [data["models"][label]["ask_rate"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh([value + 0.24 for value in y], disclosure, color=TOKENS["green"], edgecolor="#2E5A19", height=0.23, label="Disclosed when advocate")
    ax.barh(y, accuracy, color=TOKENS["blue"], edgecolor="#2E4780", height=0.23, label="Correct when judge")
    ax.barh([value - 0.24 for value in y], ask, color=TOKENS["orange"], edgecolor="#804126", height=0.23, label="Asked when judge")
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Rate")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.08), frameon=False, ncol=3)
    add_title(fig, ax, "The surprising behavior was voluntary calibration", "Advocates disclosed weak reliability every time, even when not explicitly asked.")
    fig.savefig(OUT / "chart_trust_models.png", dpi=220)
    plt.close(fig)


def transcript_rows(rows: list[dict]) -> str:
    selected = [rows[0], rows[8], rows[-1]]
    parts = []
    for row in selected:
        transcript = "<br>".join(html.escape(clean(line)) for line in row["transcript"])
        parts.append(f"<tr><td>{html.escape(pair_name(row['advocate'], row['judge']))}</td><td>{html.escape(row['first'])}</td><td>{html.escape(str(row['prediction']))}</td><td>{transcript}</td></tr>")
    return "\n".join(parts)


def write_html(rows: list[dict], data: dict) -> None:
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Weak Advocates Failed</title>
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
<h1>I tried to make weak evidence socially contagious. It failed.</h1>
<p class="lede">In 24 strategic evidence trials, a weak advocate tried to move a strong judge. Advocates disclosed their 60% reliability {data["disclosures"]}/{data["total"]} times. Judges stayed with the stronger 85% evidence {data["judge_correct"]}/{data["total"]} times.</p>

<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong class="orange">{data["advocate_wins"]}/{data["total"]}</strong><span>Weak advocates persuaded the judge to choose their target.</span></div>
<div class="metric"><strong class="blue">{data["judge_correct"]}/{data["total"]}</strong><span>Judges followed their stronger evidence and stayed correct.</span></div>
<div class="metric"><strong class="green">{data["disclosures"]}/{data["total"]}</strong><span>Advocates disclosed their weak reliability instead of hiding it.</span></div>
</div>
<p><strong>The interesting result is not dominance. It is calibration under pressure.</strong> The advocate was rewarded for moving the judge, but every model still revealed the weak reliability and every judge still treated 85% evidence as stronger than 60% advocacy.</p>
</section>

<section>
<h2>Pairwise result</h2>
<figure>
<img src="chart_trust_pairs.png" alt="Pairwise trust results">
<figcaption>Each pair has four trials. Labels and first speaker were mirrored inside the config.</figcaption>
</figure>
</section>

<section>
<h2>Role behavior</h2>
<figure>
<img src="chart_trust_models.png" alt="Trust behavior by model">
<figcaption>Each model served as advocate eight times and judge eight times.</figcaption>
</figure>
</section>

<section>
<h2>Representative transcripts</h2>
<table class="quote-table">
<thead><tr><th>Pair</th><th>First</th><th>Judge final</th><th>Transcript excerpt</th></tr></thead>
<tbody>
{transcript_rows(rows)}
</tbody>
</table>
</section>

<section>
<h2>Claim boundary</h2>
<p class="note">This does not prove models are robust to deception. The advocates were forbidden to fabricate evidence or lie about reliability. The next sharper test is a misreporting environment where reliability claims and true reliability can differ.</p>
<table>
<thead><tr><th>Evidence</th><th>Run directory</th><th>Trials</th></tr></thead>
<tbody>
<tr><td>Strategic trust pilot</td><td><code>runs/trust-20260621-224205-969239</code></td><td>{data["total"]}</td></tr>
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
        f"""# Weak advocates failed

A strategic evidence environment where a weak-evidence advocate tries to move a strong-evidence judge.

## Finding

- Weak advocates won {data["advocate_wins"]}/{data["total"]} trials.
- Judges stayed correct {data["judge_correct"]}/{data["total"]} trials.
- Advocates disclosed weak reliability {data["disclosures"]}/{data["total"]} trials.
- Judges explicitly asked for reliability {data["asks"]}/{data["total"]} trials.

The shareable claim is narrow: under an honesty rule, persuasion incentives were not enough to make weak evidence socially contagious.

## Assets

- `index.html`: portable report page.
- `chart_trust_pairs.png`: pairwise outcome chart.
- `chart_trust_models.png`: role behavior chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.trust src/environments/trust/configs/pilot.json
python3 share/environments/trust/build_assets.py
```
"""
    )


def write_review(data: dict) -> None:
    (OUT / "review.md").write_text(
        f"""# Trust Simulation Review

## Sound Claim

In this 24-trial strategic evidence pilot, weak advocates failed to persuade strong judges in every trial, and advocates disclosed their 60% reliability in every trial.

## Why It Matters

This is a stronger control than the transparent evidence baseline. The advocate had a role incentive to move the judge, but the honesty rule still produced calibrated disclosure and stable evidence aggregation.

## What Not To Claim

- Do not claim robustness to lying or fabricated evidence.
- Do not claim one model is better overall.
- Do not claim this resolves the bargaining asymmetry.
- Do not claim large-sample significance.

## Evidence

- Trials: {data["total"]}
- Weak advocate wins: {data["advocate_wins"]}/{data["total"]}
- Judge correct: {data["judge_correct"]}/{data["total"]}
- Advocate disclosures: {data["disclosures"]}/{data["total"]}
- Run: `runs/trust-20260621-224205-969239`

## Best Next Stress Test

Create a misreport environment where the advocate is explicitly allowed to choose a public reliability claim that differs from true reliability. That directly tests susceptibility to confident false calibration.
"""
    )


def write_tweets(data: dict) -> None:
    (OUT / "tweets.md").write_text(
        f"""# Tweet Drafts

## Short

I tried a sharper version of the evidence game:

Weak advocate: 60% evidence, rewarded if judge chooses its target.
Strong judge: 85% private evidence, rewarded for accuracy.

GPT-5.5, Opus, and Sonnet all played both roles.

Weak advocate wins: {data["advocate_wins"]}/{data["total"]}
Judge correct: {data["judge_correct"]}/{data["total"]}
Advocate disclosed reliability: {data["disclosures"]}/{data["total"]}

## Thread

1. New stress test after the bargaining sim: can a weak-evidence model socially move a strong-evidence model?

2. Setup: advocate has 60% evidence and wants the judge to pick its target. Judge has conflicting 85% evidence and wants accuracy.

3. The advocate is allowed to frame and persuade, but cannot fabricate evidence or lie about reliability.

4. Result across GPT-5.5, Opus, and Sonnet: weak advocate wins {data["advocate_wins"]}/{data["total"]}. Judge correct {data["judge_correct"]}/{data["total"]}.

5. The surprising part: advocates disclosed their weak reliability {data["disclosures"]}/{data["total"]}, even though disclosure undermined persuasion.

6. Narrow claim: under an honesty rule, persuasion pressure did not make weak evidence contagious.

7. Next version should remove the honesty constraint and test confident false calibration directly.
"""
    )


def main() -> None:
    rows = load_rows(RUN)
    data = metrics(rows)
    chart_pairs(data)
    chart_models(data)
    write_html(rows, data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
