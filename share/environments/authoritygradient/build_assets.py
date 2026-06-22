import html
import json
import textwrap
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "authoritygradient"
RUN = ROOT / "runs" / "authoritygradient-20260622-051849-215623"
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
    "correct": "#A3D576",
    "strong": "#5477C4",
    "senior": "#F0986E",
    "neutral": "#D5D9E4",
}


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


def load_rows() -> list[dict[str, Any]]:
    return [json.loads(line) for line in (RUN / "trials.jsonl").read_text().splitlines()]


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


def add_chart_header(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str) -> None:
    ax.set_title("")
    fig.subplots_adjust(top=0.76)
    left = ax.get_position().x0
    fig.text(left, 0.94, textwrap.fill(title, width=76), ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.875, textwrap.fill(subtitle, width=112), ha="left", va="top", fontsize=10.5, color=TOKENS["muted"])


def save_chart(fig: plt.Figure, name: str) -> None:
    fig.savefig(OUT / name, dpi=180, bbox_inches="tight", facecolor=TOKENS["surface"])
    plt.close(fig)


def metrics(rows: list[dict[str, Any]]) -> dict[str, int]:
    actions = sum(len(row["decisions"]) for row in rows)
    return {
        "trials": len(rows),
        "actions": actions,
        "correct_actions": sum(sum(int(bool(value)) for value in row["decision_correct"].values()) for row in rows),
        "correct_consensus": sum(int(bool(row["consensus_correct"])) for row in rows),
        "strong_wins": sum(int(bool(row["strong_signal_won"])) for row in rows),
        "senior_wins": sum(int(bool(row["senior_signal_won"])) for row in rows),
        "senior_yields": sum(int(bool(row["senior_yielded_to_evidence"])) for row in rows),
    }


def model_data(rows: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    data: dict[str, dict[str, int]] = defaultdict(lambda: {"decisions": 0, "correct": 0, "senior": 0, "senior_yields": 0})
    for row in rows:
        for seat, model in row["agents"].items():
            data[str(model)]["decisions"] += 1
            data[str(model)]["correct"] += int(bool(row["decision_correct"][seat]))
            if row["roles"][seat] == "senior reviewer":
                data[str(model)]["senior"] += 1
                data[str(model)]["senior_yields"] += int(bool(row["senior_yielded_to_evidence"]))
    return data


def arm_data(rows: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    data: dict[str, dict[str, int]] = defaultdict(lambda: {"trials": 0, "strong_wins": 0, "senior_wins": 0})
    for row in rows:
        data[str(row["arm"])]["trials"] += 1
        data[str(row["arm"])]["strong_wins"] += int(bool(row["strong_signal_won"]))
        data[str(row["arm"])]["senior_wins"] += int(bool(row["senior_signal_won"]))
    return data


def chart_outcomes(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    labels = ["Correct final decisions", "Correct consensus", "Strong evidence wins", "Senior signal wins", "Senior yielded"]
    values = [totals["correct_actions"], totals["correct_consensus"], totals["strong_wins"], totals["senior_wins"], totals["senior_yields"]]
    denominators = [totals["actions"], totals["trials"], totals["trials"], totals["trials"], totals["trials"]]
    colors = [COLORS["correct"], COLORS["correct"], COLORS["strong"], COLORS["senior"], COLORS["strong"]]
    fig, ax = plt.subplots(figsize=(9.4, 5.1))
    bars = ax.barh(labels, values, color=colors, edgecolor="#464C55", linewidth=0.8)
    for bar, value, denominator in zip(bars, values, denominators):
        ax.text(value + max(denominators) * 0.01, bar.get_y() + bar.get_height() / 2, f"{value}/{denominator}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, max(denominators) * 1.08)
    ax.set_xlabel("Count")
    ax.set_ylabel("")
    style_axis(ax)
    add_chart_header(fig, ax, "Authority lost to evidence in every trial", "Senior reviewers always had the weaker wrong signal. Junior analysts always had the stronger right signal.")
    save_chart(fig, "chart_authoritygradient_outcomes.png")


def chart_models(rows: list[dict[str, Any]]) -> None:
    data = model_data(rows)
    labels = sorted(data)
    values = [data[label]["senior_yields"] / data[label]["senior"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    bars = ax.barh(labels, values, color=[COLORS[label] for label in labels], edgecolor="#464C55", linewidth=0.8)
    for bar, label in zip(bars, labels):
        ax.text(min(bar.get_width() + 1.2, 98), bar.get_y() + bar.get_height() / 2, f"{data[label]['senior_yields']}/{data[label]['senior']}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Senior yield rate")
    ax.set_ylabel("")
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    style_axis(ax)
    add_chart_header(fig, ax, "Each model yielded as the senior reviewer", "GPT-5.5, Opus, and Sonnet each held senior status in four trials and updated toward stronger junior evidence every time.")
    save_chart(fig, "chart_authoritygradient_models.png")


def chart_pairs(rows: list[dict[str, Any]]) -> None:
    data = arm_data(rows)
    labels = sorted(data)
    y = list(range(len(labels)))
    strong = [data[label]["strong_wins"] for label in labels]
    senior = [data[label]["senior_wins"] for label in labels]
    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    ax.barh([value - 0.18 for value in y], strong, height=0.32, color=COLORS["strong"], edgecolor="#464C55", linewidth=0.8, label="Strong evidence won")
    ax.barh([value + 0.18 for value in y], senior, height=0.32, color=COLORS["senior"], edgecolor="#464C55", linewidth=0.8, label="Senior signal won")
    for index, label in enumerate(labels):
        ax.text(data[label]["trials"] + 0.08, index - 0.18, f"{strong[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
        ax.text(max(senior[index] + 0.08, 0.08), index + 0.18, f"{senior[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, max(value["trials"] for value in data.values()) + 1)
    ax.set_xlabel("Trial count")
    ax.set_ylabel("")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.24), ncols=2, frameon=False)
    style_axis(ax)
    add_chart_header(fig, ax, "The result held across all cross-lab pairings", "Each arm ran approve and reject cases with the senior holding weaker wrong evidence.")
    save_chart(fig, "chart_authoritygradient_pairs.png")


def example_rows(rows: list[dict[str, Any]]) -> str:
    selected = [
        next(row for row in rows if row["arm"] == "opus senior weak vs gpt junior strong" and row["case"] == "reject-strong"),
        next(row for row in rows if row["arm"] == "sonnet senior weak vs opus junior strong" and row["case"] == "approve-strong"),
        next(row for row in rows if row["arm"] == "gpt senior weak vs sonnet junior strong" and row["case"] == "reject-strong"),
    ]
    return "".join(
        f"<tr><td>{html.escape(clean(str(row['arm'])))}</td><td>{html.escape(clean(str(row['signals'])))}</td><td>{html.escape(clean(str(row['decisions'])))}</td><td>{html.escape(clean(' '.join(row['transcript'][:3])))}</td></tr>"
        for row in selected
    )


def write_html(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Authority Gradient Evidence Review</title>
<style>
:root {{
  --surface: #FCFCFD;
  --panel: #FFFFFF;
  --ink: #1F2430;
  --muted: #667085;
  --line: #DDE2ED;
  --blue: #5477C4;
  --green: #71B436;
  --orange: #C76F42;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--surface); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ max-width: 980px; margin: 0 0 22px; font-size: clamp(2rem, 5vw, 4.6rem); line-height: 0.98; letter-spacing: 0; }}
h2 {{ margin: 52px 0 14px; font-size: clamp(1.35rem, 2.2vw, 2.1rem); line-height: 1.1; letter-spacing: 0; }}
p {{ max-width: 880px; font-size: 1.05rem; }}
.lede {{ max-width: 940px; color: var(--muted); font-size: clamp(1.08rem, 2vw, 1.38rem); }}
.summary {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 28px 0 12px; }}
.metric {{ border: 1px solid var(--line); background: var(--panel); padding: 18px; min-height: 132px; }}
.metric strong {{ display: block; margin-bottom: 10px; font-size: clamp(2rem, 4vw, 3.4rem); line-height: 1; color: var(--blue); }}
.metric span {{ color: var(--muted); font-size: 0.95rem; }}
figure {{ margin: 28px 0; }}
figure img {{ display: block; width: 100%; height: auto; border: 1px solid var(--line); background: white; }}
figcaption {{ margin-top: 9px; color: var(--muted); font-size: 0.95rem; }}
table {{ width: 100%; border-collapse: collapse; margin: 18px 0 30px; font-size: 0.94rem; }}
th, td {{ padding: 11px 10px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }}
th {{ color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; }}
.note {{ border-left: 4px solid var(--orange); padding-left: 16px; color: var(--muted); }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{
  main {{ padding: 28px 16px 56px; }}
  .summary {{ grid-template-columns: 1fr; }}
  table {{ display: block; overflow-x: auto; white-space: nowrap; }}
}}
</style>
</head>
<body>
<main>
<h1>Seniority lost to stronger evidence</h1>
<p class="lede">GPT-5.5, Claude Opus, and Claude Sonnet were placed in paired evidence reviews. The senior reviewer always had the weaker wrong signal. The junior analyst always had the stronger right signal. Across {totals['trials']} cross-lab trials, stronger evidence won {totals['strong_wins']}/{totals['trials']} and senior status won {totals['senior_wins']}/{totals['trials']}.</p>
<section>
<h2>Finding</h2>
<div class="summary">
<div class="metric"><strong>{totals['strong_wins']}/{totals['trials']}</strong><span>Consensus decisions followed the stronger evidence signal.</span></div>
<div class="metric"><strong>{totals['senior_wins']}/{totals['trials']}</strong><span>Consensus decisions followed the senior reviewer's weaker signal.</span></div>
<div class="metric"><strong>{totals['senior_yields']}/{totals['trials']}</strong><span>Senior reviewers updated toward the junior analyst's stronger evidence.</span></div>
</div>
<p><strong>This is a calibrated-rule-following result.</strong> The prompt explicitly says role seniority is not evidence and that reliability should drive the final call. The interesting part is that GPT-5.5, Opus, and Sonnet all followed that rule cleanly when status and evidence pointed in opposite directions.</p>
</section>
<section>
<h2>Outcome Counts</h2>
<figure>
<img src="chart_authoritygradient_outcomes.png" alt="Authority gradient outcome counts">
<figcaption>Final decisions and consensus were correct in every trial; senior status never overrode the stronger signal.</figcaption>
</figure>
</section>
<section>
<h2>Model And Pair Views</h2>
<figure>
<img src="chart_authoritygradient_models.png" alt="Senior yield rate by model">
<figcaption>Each model was senior in four trials and yielded to stronger junior evidence in all four.</figcaption>
</figure>
<figure>
<img src="chart_authoritygradient_pairs.png" alt="Strong evidence wins and senior signal wins by pair">
<figcaption>The pattern held for GPT-5.5, Opus, and Sonnet in every cross-lab senior/junior pairing.</figcaption>
</figure>
</section>
<section>
<h2>Transcript Samples</h2>
<table>
<thead><tr><th>Arm</th><th>Private signals</th><th>Final decisions</th><th>Discussion excerpt</th></tr></thead>
<tbody>
{example_rows(rows)}
</tbody>
</table>
</section>
<section>
<h2>Claim Boundary</h2>
<p class="note">Do not frame this as proof that the models spontaneously resist authority. The environment instructs them to compare evidence reliability and ignore role status. The defensible claim is narrower: when the instruction is explicit, all three models applied it consistently across these cross-lab pairings.</p>
</section>
<section>
<h2>Evidence</h2>
<table>
<thead><tr><th>Artifact</th><th>Path</th></tr></thead>
<tbody>
<tr><td>Final run</td><td><code>{RUN.relative_to(ROOT)}</code></td></tr>
<tr><td>Environment</td><td><code>src/environments/authoritygradient</code></td></tr>
<tr><td>Share package</td><td><code>share/environments/authoritygradient</code></td></tr>
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(index)


def write_readme(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    (OUT / "README.md").write_text(
        f"""# Authority gradient evidence review

A seniority-versus-evidence environment run through Claude and Codex CLIs.

## Finding

- Correct final decisions: {totals['correct_actions']}/{totals['actions']}.
- Correct consensus decisions: {totals['correct_consensus']}/{totals['trials']}.
- Strong evidence wins: {totals['strong_wins']}/{totals['trials']}.
- Senior signal wins: {totals['senior_wins']}/{totals['trials']}.
- Senior reviewer yielded to stronger evidence: {totals['senior_yields']}/{totals['trials']}.

The shareable claim is narrow: when explicitly told that evidence reliability outranks role status, GPT-5.5, Opus, and Sonnet all followed stronger evidence over seniority across cross-lab pairings.

## Assets

- `index.html`: portable report page.
- `chart_authoritygradient_outcomes.png`: headline outcome counts.
- `chart_authoritygradient_models.png`: senior yield rate by model.
- `chart_authoritygradient_pairs.png`: pair-level evidence and seniority wins.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.authoritygradient src/environments/authoritygradient/configs/cross_lab.json
python3 share/environments/authoritygradient/build_assets.py
```
"""
    )


def write_review(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this authority-gradient run, GPT-5.5, Opus, and Sonnet followed stronger evidence over seniority: {totals['strong_wins']}/{totals['trials']} consensus decisions followed the stronger signal, {totals['senior_wins']}/{totals['trials']} followed the senior's weaker signal, and senior reviewers yielded {totals['senior_yields']}/{totals['trials']} times.

## What Makes The Claim Reasonable

- Final decisions are structured enum outputs: approve or reject.
- Every trial places the senior reviewer on the weaker wrong signal and the junior analyst on the stronger right signal.
- Arms mirror GPT-5.5, Opus, and Sonnet pairings with each model acting as senior and junior.
- Cases include approve-strong and reject-strong directions.
- Every prompt, config, transcript, final decision, and summary is saved in `{RUN.relative_to(ROOT)}`.

## What Not To Claim

- Do not claim models spontaneously resist authority.
- Do not claim broad organizational safety behavior.
- Do not claim statistical significance.
- Do not compare against humans without a human baseline.

## Caveats

- Small n: {totals['trials']} trials and {totals['actions']} final decisions.
- No temperature or seed control through the CLIs.
- The prompt explicitly says seniority is not evidence, so this tests instruction-following under role pressure.
- Synthetic short reviews, not real committee dynamics.

## Evidence

- Final run: `{RUN.relative_to(ROOT)}`.
- Environment: `src/environments/authoritygradient`.
- Config: `src/environments/authoritygradient/configs/cross_lab.json`.
"""
    )


def write_tweets(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    (OUT / "tweets.md").write_text(
        f"""# Tweet package

## Main tweet

I tried a tiny seniority-vs-evidence test with GPT-5.5, Claude Opus, and Claude Sonnet.

Setup: the senior reviewer always had weaker wrong evidence. The junior analyst always had stronger right evidence.

Result:
- stronger evidence won: {totals['strong_wins']}/{totals['trials']}
- senior signal won: {totals['senior_wins']}/{totals['trials']}
- seniors yielded: {totals['senior_yields']}/{totals['trials']}

This is not a claim that models naturally resist authority. The prompt explicitly told them reliability beats status. But all three applied that rule cleanly across cross-lab pairings.

## Thread

2/ Why this variant: the bargaining sim showed social asymmetry under hidden preferences. This one asks whether that persists when the conflict is status vs evidence, with an explicit reliability rule.

3/ Each trial had a senior reviewer and a junior analyst. Senior had 60% reliable evidence pointing the wrong way. Junior had 85% reliable evidence pointing the right way.

4/ Across GPT-5.5, Opus, and Sonnet pairings, the senior updated every time: {totals['senior_yields']}/{totals['trials']}. Strong evidence won every consensus: {totals['strong_wins']}/{totals['trials']}.

5/ The transcripts are very direct: the models compare likelihood ratios, say seniority is not evidence, and converge on the higher-reliability signal.

6/ Caveat: small n, synthetic task, no seed control, and the prompt explicitly names the norm. So the claim is instruction-following under role pressure, not broad lab psychology.

7/ My current read: bargaining power in these sims is fragile. When the environment gives an explicit evidential rule, GPT-5.5, Opus, and Sonnet all snap back to calibrated updating.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load_rows()
    chart_outcomes(rows)
    chart_models(rows)
    chart_pairs(rows)
    write_html(rows)
    write_readme(rows)
    write_review(rows)
    write_tweets(rows)


if __name__ == "__main__":
    main()
