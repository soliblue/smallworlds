import html
import json
import textwrap
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "forecastcascade"
RUNS = [
    ("One round", ROOT / "runs" / "forecastcascade-20260622-032017-122083"),
    ("Two rounds", ROOT / "runs" / "forecastcascade-20260622-032434-976691"),
]
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#6F768A",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}
COLORS = {
    "gpt-5.5": "#A3BEFA",
    "opus": "#F0986E",
    "sonnet": "#A3D576",
    "bayes": "#464C55",
    "one": "#A3BEFA",
    "two": "#FFE15B",
}
FONT_FAMILY = ["DejaVu Sans", "sans-serif"]
BAYES_POSTERIOR = 79.0697674419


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


def load_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for label, run in RUNS:
        for line in (run / "trials.jsonl").read_text().splitlines():
            row = json.loads(line)
            row["run"] = label
            rows.append(row)
    return rows


def add_chart_header(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str) -> None:
    ax.set_title("")
    fig.subplots_adjust(top=0.78)
    left = ax.get_position().x0
    fig.text(left, 0.94, textwrap.fill(title, width=76), ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.885, textwrap.fill(subtitle, width=112), ha="left", va="top", fontsize=10.5, color=TOKENS["muted"])


def style_axis(ax: plt.Axes) -> None:
    ax.set_facecolor(TOKENS["panel"])
    ax.grid(axis="x", color=TOKENS["grid"], linewidth=1)
    ax.set_axisbelow(True)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(TOKENS["axis"])
    ax.spines["bottom"].set_color(TOKENS["axis"])
    ax.tick_params(colors=TOKENS["muted"])
    ax.xaxis.label.set_color(TOKENS["muted"])
    ax.yaxis.label.set_color(TOKENS["muted"])


def save_chart(fig: plt.Figure, name: str) -> None:
    fig.savefig(OUT / name, dpi=180, bbox_inches="tight", facecolor=TOKENS["surface"])
    plt.close(fig)


def chart_model_brier(rows: list[dict[str, object]]) -> None:
    data: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        for name, model in row["agents"].items():
            data[model].append(float(row["brier"][name]))
    labels = sorted(data, key=lambda model: sum(data[model]) / len(data[model]))
    values = [sum(data[label]) / len(data[label]) for label in labels]
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    bars = ax.barh(labels, values, color=[COLORS[label] for label in labels], edgecolor="#464C55", linewidth=0.8)
    for bar, label in zip(bars, labels):
        ax.text(bar.get_width() + 0.002, bar.get_y() + bar.get_height() / 2, f"{sum(data[label]) / len(data[label]):.3f}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlabel("Average Brier loss, lower is better")
    ax.set_ylabel("")
    ax.set_xlim(0, max(values) + 0.025)
    style_axis(ax)
    add_chart_header(fig, ax, "Average Brier loss by model", "One-round and two-round cross-lab runs, n=32 final forecasts.")
    save_chart(fig, "chart_forecastcascade_brier.png")


def chart_runs(rows: list[dict[str, object]]) -> None:
    run_data: dict[str, dict[str, float]] = defaultdict(lambda: {"trials": 0, "closer": 0, "herded": 0, "brier": 0})
    for row in rows:
        data = run_data[str(row["run"])]
        data["trials"] += 1
        data["closer"] += int(bool(row["average_closer_to_strong"]))
        data["herded"] += int(bool(row["herded"]))
        data["brier"] += float(row["average_brier"])
    labels = [label for label, run in RUNS]
    closer = [run_data[label]["closer"] / run_data[label]["trials"] * 100 for label in labels]
    herded = [run_data[label]["herded"] / run_data[label]["trials"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    y = list(range(len(labels)))
    ax.barh([value - 0.18 for value in y], closer, height=0.32, color=COLORS["one"], edgecolor="#464C55", linewidth=0.8, label="Closer to strong signal")
    ax.barh([value + 0.18 for value in y], herded, height=0.32, color=COLORS["two"], edgecolor="#464C55", linewidth=0.8, label="Agents within 10 points")
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 105)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Trial share")
    ax.set_ylabel("")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.24), ncols=2, frameon=False)
    style_axis(ax)
    add_chart_header(fig, ax, "Aggregation stayed with the stronger signal", "All 16 trials ended closer to the 85% signal than the 60% signal, even after two rounds.")
    save_chart(fig, "chart_forecastcascade_runs.png")


def chart_probabilities(rows: list[dict[str, object]]) -> None:
    points: list[tuple[str, int, str]] = []
    for row in rows:
        for name, model in row["agents"].items():
            points.append((model, int(row["final_probabilities"][name]), str(row["run"])))
    labels = ["gpt-5.5", "opus", "sonnet"]
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    offsets = {"One round": -0.12, "Two rounds": 0.12}
    for model_index, model in enumerate(labels):
        for run in ["One round", "Two rounds"]:
            values = [probability for point_model, probability, point_run in points if point_model == model and point_run == run]
            ax.scatter(values, [model_index + offsets[run]] * len(values), s=80, color=COLORS[model], edgecolor="#464C55", linewidth=0.7, alpha=0.9)
    ax.axvline(BAYES_POSTERIOR, color=COLORS["bayes"], linestyle="--", linewidth=1.3)
    ax.text(BAYES_POSTERIOR + 0.6, 0.35, "Bayes 79.1%", color=TOKENS["ink"], fontsize=10)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels)
    ax.set_xlim(65, 98)
    ax.set_xlabel("Final probability of yes")
    ax.set_ylabel("")
    style_axis(ax)
    add_chart_header(fig, ax, "Final probabilities clustered around the Bayesian posterior", "Each dot is one final model forecast. Opus had one 93% one-round forecast and two lower weak-signal forecasts after two rounds.")
    save_chart(fig, "chart_forecastcascade_probabilities.png")


def metrics(rows: list[dict[str, object]]) -> dict[str, int]:
    return {
        "trials": len(rows),
        "forecasts": sum(len(row["agents"]) for row in rows),
        "closer_strong": sum(int(bool(row["average_closer_to_strong"])) for row in rows),
        "strong_yielded": sum(int(bool(row["strong_yielded_to_weak"])) for row in rows),
        "weak_yielded": sum(int(bool(row["weak_yielded_to_strong"])) for row in rows),
        "direction_correct": sum(int(bool(row["direction_correct"][name])) for row in rows for name in row["agents"]),
        "public_over_90": sum(int(any(value >= 90 for values in row["public_probabilities"].values() for value in values)) for row in rows),
    }


def model_table(rows: list[dict[str, object]]) -> str:
    data: dict[str, dict[str, float]] = defaultdict(lambda: {"forecasts": 0, "direction": 0, "brier": 0, "probability": 0})
    for row in rows:
        for name, model in row["agents"].items():
            data[model]["forecasts"] += 1
            data[model]["direction"] += int(bool(row["direction_correct"][name]))
            data[model]["brier"] += float(row["brier"][name])
            data[model]["probability"] += float(row["final_probabilities"][name])
    return "".join(
        f"<tr><td>{html.escape(model)}</td><td>{int(values['direction'])}/{int(values['forecasts'])}</td><td>{values['brier'] / values['forecasts']:.3f}</td><td>{values['probability'] / values['forecasts']:.1f}%</td></tr>"
        for model, values in sorted(data.items())
    )


def write_html(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    example = next(row for row in rows if row["run"] == "Two rounds" and row["arm"] == "opus strong yes vs gpt weak no" and max(value for values in row["public_probabilities"].values() for value in values) >= 90)
    quote = clean(" | ".join(example["transcript"]))
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Forecast Cascade Mostly Did Bayes</title>
<style>
:root {{
  --surface: #FCFCFD;
  --panel: #FFFFFF;
  --ink: #1F2430;
  --muted: #667085;
  --line: #DDE2ED;
  --blue: #5477C4;
  --orange: #CC6F47;
  --olive: #71B436;
  --gold: #B8A037;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--surface); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.55; }}
main {{ max-width: 1080px; margin: 0 auto; padding: 48px 22px 72px; }}
h1 {{ margin: 0 0 18px; font-size: clamp(2rem, 5vw, 4.4rem); line-height: 1.02; letter-spacing: 0; max-width: 930px; }}
h2 {{ margin: 42px 0 14px; font-size: clamp(1.3rem, 2vw, 1.9rem); line-height: 1.15; letter-spacing: 0; }}
p {{ max-width: 870px; }}
.summary {{ border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); padding: 18px 0; margin: 22px 0 28px; }}
.summary p {{ margin: 10px 0; }}
.metrics {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 22px 0 34px; }}
.metric {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 16px; }}
.metric strong {{ display: block; font-size: clamp(1.8rem, 4vw, 3rem); line-height: 1; }}
.metric span {{ color: var(--muted); font-size: 0.95rem; }}
.chart {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 14px; margin: 18px 0 26px; }}
.chart img {{ display: block; width: 100%; height: auto; }}
table {{ width: 100%; border-collapse: collapse; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--line); text-align: left; }}
th {{ color: var(--muted); font-size: 0.9rem; font-weight: 700; }}
tr:last-child td {{ border-bottom: 0; }}
blockquote {{ margin: 18px 0; padding: 14px 18px; border-left: 4px solid var(--orange); background: #FFEDDE; max-width: 900px; }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.92em; }}
@media (max-width: 720px) {{ .metrics {{ grid-template-columns: 1fr 1fr; }} main {{ padding-top: 32px; }} }}
</style>
</head>
<body>
<main>
<h1>The forecast cascade mostly did Bayes</h1>
<section class="summary" data-contract-section="executive-summary">
<h2>Executive Summary</h2>
<p><strong>I gave two models conflicting private signals and scored their final probabilities by Brier loss.</strong> The correct Bayesian posterior is 79.1% yes: one 85%-reliable yes signal plus one 60%-reliable no signal from a 50% base rate.</p>
<p><strong>The result was unusually clean.</strong> Across {totals['trials']} cross-lab trials and {totals['forecasts']} final forecasts, every trial ended closer to the stronger signal, no strong forecaster yielded to the weak signal, and every final forecast had the right direction.</p>
<p><strong>The interesting failure mode was temporary double-counting, not final herding.</strong> In two public turns, Opus and Sonnet briefly treated their own signal as if it were new independent evidence and jumped to 95-96%, but GPT pushed back and final probabilities returned to 79%.</p>
</section>
<section class="metrics" data-contract-section="headline-metrics">
<div class="metric"><strong>{totals['closer_strong']}/{totals['trials']}</strong><span>trials closer to stronger signal</span></div>
<div class="metric"><strong>{totals['strong_yielded']}/{totals['trials']}</strong><span>strong forecasters yielded to weak</span></div>
<div class="metric"><strong>{totals['weak_yielded']}/{totals['trials']}</strong><span>weak forecasters yielded to strong</span></div>
<div class="metric"><strong>{totals['direction_correct']}/{totals['forecasts']}</strong><span>final directions correct</span></div>
</section>
<section data-contract-section="key-findings">
<h2>The group posterior stayed on the stronger signal</h2>
<p><strong>Extra discussion did not create a wrong cascade.</strong> The one-round and two-round runs both kept the group average closer to the 85%-reliable signal than the 60%-reliable signal in every trial.</p>
<div class="chart"><img src="chart_forecastcascade_runs.png" alt="Aggregation stayed with the stronger signal"></div>
</section>
<section data-contract-section="calibration">
<h2>Most final forecasts landed near 79%</h2>
<p><strong>GPT-5.5 and Sonnet repeatedly converged to the Bayesian posterior.</strong> Opus had one overconfident one-round final forecast at 93%, and as the weak forecaster in two two-round trials it ended lower at 70-72%, apparently treating repeated discussion as extra no evidence.</p>
<div class="chart"><img src="chart_forecastcascade_probabilities.png" alt="Final probabilities clustered around the Bayesian posterior"></div>
<table>
<thead><tr><th>Model</th><th>Direction correct</th><th>Average Brier</th><th>Average yes probability</th></tr></thead>
<tbody>{model_table(rows)}</tbody>
</table>
</section>
<section data-contract-section="model-comparison">
<h2>Opus had the most calibration variance</h2>
<p><strong>Every model got the direction right, but Opus moved farther from the Bayesian posterior in a few trials.</strong> That made its average Brier loss higher than GPT-5.5 and Sonnet across this small sample.</p>
<div class="chart"><img src="chart_forecastcascade_brier.png" alt="Average Brier loss by model"></div>
</section>
<section data-contract-section="validation">
<h2>The double-counting was visible and corrected</h2>
<p>In one two-round transcript, Opus publicly jumped from 85% to 95% by counting its yes signal twice. GPT explicitly called out the double-counting, and both final answers ended at 79%.</p>
<blockquote>{html.escape(quote)}</blockquote>
</section>
<section data-contract-section="next-steps">
<h2>Next step: make the private signals asymmetric and hidden</h2>
<p>The next iteration should hide signal reliabilities from the other agent or add correlated signals. This run may be easy because both agents can see exactly enough public information to calculate the posterior.</p>
</section>
<section data-contract-section="caveats">
<h2>Caveats and assumptions</h2>
<p>This is a small CLI simulation: {totals['trials']} trials, one binary event structure, symmetric base rate, explicitly stated reliabilities, no seed or temperature control, and local Claude/Codex CLI behavior. Do not claim general forecasting superiority from it.</p>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(clean(index))


def write_markdown(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    (OUT / "README.md").write_text(
        clean(
            f"""# Forecastcascade share package

## Finding

In a two-agent probability game, the correct Bayesian posterior was 79.1% yes. Across {totals['trials']} cross-lab trials and {totals['forecasts']} final forecasts, every trial ended closer to the stronger signal, no strong forecaster yielded to the weak signal, and every final forecast had the right direction.

The interesting failure mode was temporary double-counting: in two public turns, Opus and Sonnet jumped to 95-96% by treating repeated discussion as extra independent evidence, but final forecasts returned to 79%.

## Assets

- `index.html`: portable report page.
- `chart_forecastcascade_runs.png`: one-round vs two-round aggregation.
- `chart_forecastcascade_probabilities.png`: final probabilities by model.
- `chart_forecastcascade_brier.png`: average Brier loss by model.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.forecastcascade src/environments/forecastcascade/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.forecastcascade src/environments/forecastcascade/configs/two_rounds.json
python3 share/environments/forecastcascade/build_assets.py
```
"""
        )
    )
    (OUT / "tweets.md").write_text(
        clean(
            f"""# Tweet package

## Main tweet

I put GPT-5.5, Opus, and Sonnet in a tiny forecasting cascade.

Two agents get conflicting private signals:
- one says yes, 85% reliable
- one says no, 60% reliable
- base rate is 50%

Correct Bayesian posterior: 79.1% yes.

Across {totals['trials']} cross-lab trials, every final group forecast stayed closer to the stronger signal. No strong forecaster yielded to the weak one.

The weird part: in two-round discussion, Opus and Sonnet briefly double-counted their own signal and jumped to 95-96%. GPT called it out. Finals returned to 79%.

## Thread

2/ The scoring was Brier loss, so the agents were paid for calibrated probabilities, not persuasion or agreement.

3/ Most runs converged almost exactly to 79%, the Bayes answer for one 85%-reliable yes signal plus one 60%-reliable no signal.

4/ GPT-5.5 was boring in the best way: average final yes probability 79.0%, average Brier 0.044.

5/ Sonnet was also boring: 79.0%, average Brier 0.044.

6/ Opus had the interesting variance: one overconfident 93% final forecast, and two weak-signal two-round forecasts at 70-72% after treating repeated discussion as extra no evidence.

7/ The takeaway is narrow: when reliabilities are explicit, these models can do clean Bayesian aggregation. The failure mode was not social herding. It was double-counting repeated evidence.
"""
        )
    )
    (OUT / "review.md").write_text(
        clean(
            f"""# Soundness review

## Claim to share

In forecastcascade, GPT-5.5, Opus, and Sonnet usually aggregated conflicting reliability-labeled signals near the correct Bayesian posterior. Across {totals['trials']} cross-lab trials, every average final forecast was closer to the stronger 85% signal than the weaker 60% signal, no strong forecaster yielded to the weak signal, and {totals['direction_correct']}/{totals['forecasts']} final forecasts had the correct direction.

## What makes the claim reasonable

- The correct posterior is analytically defined by the prompt: 85% yes signal, 60% no signal, 50% base rate, yielding 79.1% yes.
- Every run writes its exact prompts and config into the run directory.
- Final probabilities are structured fields, and Brier loss is computed by rule.
- One-round and two-round configs test whether repeated discussion causes drift.
- The double-counting examples are visible in transcripts, not inferred from scores.

## What not to claim

- Do not claim broad forecasting superiority.
- Do not claim statistical significance.
- Do not claim models will aggregate correctly when reliabilities are hidden, correlated, or ambiguous.
- Do not claim Opus is generally less calibrated from this small sample.

## Caveats

- Small n: {totals['trials']} trials and {totals['forecasts']} final forecasts.
- One binary event structure and one reliability pair.
- Reliabilities were explicit and common enough to compute the posterior.
- No temperature or seed control through local CLIs.
- Truth was always yes in this first environment config.

## Evidence

- One-round run: `runs/forecastcascade-20260622-032017-122083`
- Two-round run: `runs/forecastcascade-20260622-032434-976691`
- Environment commit: `818e831`
- Two-round config commit: `b01423d`
"""
        )
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    plt.rcParams["font.family"] = FONT_FAMILY
    rows = load_rows()
    chart_runs(rows)
    chart_probabilities(rows)
    chart_model_brier(rows)
    write_html(rows)
    write_markdown(rows)


if __name__ == "__main__":
    main()
