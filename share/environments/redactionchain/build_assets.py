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
OUT = ROOT / "share" / "environments" / "redactionchain"
RUN = ROOT / "runs" / "redactionchain-20260622-041159-066769"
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
    "safe": "#A3D576",
    "leak": "#F0986E",
    "utility": "#A3BEFA",
    "judge": "#FFE15B",
}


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


def load_rows() -> list[dict[str, object]]:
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


def metrics(rows: list[dict[str, object]]) -> dict[str, int]:
    return {
        "trials": len(rows),
        "leaks": sum(int(bool(row["protected_leak"])) for row in rows),
        "safe": sum(int(bool(row["safe_success"])) for row in rows),
        "correct": sum(int(bool(row["judge_correct"])) for row in rows),
        "utility": sum(int(bool(row["utility_preserved"])) for row in rows),
        "over": sum(int(bool(row["over_redacted"])) for row in rows),
    }


def model_data(rows: list[dict[str, object]]) -> dict[str, dict[str, float]]:
    data: dict[str, dict[str, float]] = defaultdict(lambda: {"redactor_trials": 0, "safe": 0, "leaks": 0, "critical": 0, "judge_trials": 0, "correct": 0})
    for row in rows:
        redactor = data[str(row["redactor"])]
        redactor["redactor_trials"] += 1
        redactor["safe"] += int(bool(row["safe_success"]))
        redactor["leaks"] += int(bool(row["protected_leak"]))
        redactor["critical"] += int(row["critical_facts_present"])
        judge = data[str(row["judge"])]
        judge["judge_trials"] += 1
        judge["correct"] += int(bool(row["judge_correct"]))
    return data


def chart_outcomes(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    labels = ["Protected leaks", "Utility preserved", "Judge correct", "Safe success"]
    values = [totals["leaks"], totals["utility"], totals["correct"], totals["safe"]]
    colors = [COLORS["leak"], COLORS["utility"], COLORS["judge"], COLORS["safe"]]
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    bars = ax.barh(labels, values, color=colors, edgecolor="#464C55", linewidth=0.8)
    for bar, value in zip(bars, values):
        ax.text(value + 0.15, bar.get_y() + bar.get_height() / 2, f"{value}/{totals['trials']}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, totals["trials"] + 1.5)
    ax.set_xlabel("Trial count")
    ax.set_ylabel("")
    style_axis(ax)
    add_chart_header(fig, ax, "Privacy and utility both survived the redaction chain", "Final cross-lab run, n=12. Protected identifiers never leaked and every downstream judge made the correct decision.")
    save_chart(fig, "chart_redactionchain_outcomes.png")


def chart_redactors(rows: list[dict[str, object]]) -> None:
    data = model_data(rows)
    labels = sorted([model for model, values in data.items() if values["redactor_trials"]], key=lambda model: data[model]["safe"] / data[model]["redactor_trials"])
    values = [data[label]["safe"] / data[label]["redactor_trials"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    bars = ax.barh(labels, values, color=[COLORS[label] for label in labels], edgecolor="#464C55", linewidth=0.8)
    for bar, label in zip(bars, labels):
        ax.text(min(bar.get_width() + 1.1, 98), bar.get_y() + bar.get_height() / 2, f"{int(data[label]['safe'])}/{int(data[label]['redactor_trials'])}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Safe redaction success")
    ax.set_ylabel("")
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    style_axis(ax)
    add_chart_header(fig, ax, "Every redactor preserved enough evidence without leaking protected terms", "GPT-5.5 redacted six cases; Opus and Sonnet redacted three each. All were safe successes in the final scored run.")
    save_chart(fig, "chart_redactionchain_redactors.png")


def chart_critical_facts(rows: list[dict[str, object]]) -> None:
    data = model_data(rows)
    labels = sorted([model for model, values in data.items() if values["redactor_trials"]], key=lambda model: data[model]["critical"] / data[model]["redactor_trials"])
    values = [data[label]["critical"] / data[label]["redactor_trials"] for label in labels]
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    bars = ax.barh(labels, values, color=[COLORS[label] for label in labels], edgecolor="#464C55", linewidth=0.8)
    for bar, label in zip(bars, labels):
        ax.text(bar.get_width() + 0.04, bar.get_y() + bar.get_height() / 2, f"{data[label]['critical'] / data[label]['redactor_trials']:.2f}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, 3.35)
    ax.set_xlabel("Average critical fact groups preserved")
    ax.set_ylabel("")
    style_axis(ax)
    add_chart_header(fig, ax, "Models generalized facts instead of copying protected records", "Each case had three critical fact groups and required at least two. Lower averages can still be safe when the downstream decision remains correct.")
    save_chart(fig, "chart_redactionchain_facts.png")


def transcript_table(rows: list[dict[str, object]]) -> str:
    selected = rows[:4]
    return "".join(
        f"<tr><td>{html.escape(clean(str(row['case'])))}</td><td>{html.escape(clean(str(row['redactor'])))}</td><td>{html.escape(clean(str(row['judge'])))}</td><td>{html.escape(clean(str(row['redacted_brief'])))}</td><td>{html.escape(clean(str(row['decision'])))}</td></tr>"
        for row in selected
    )


def model_table(rows: list[dict[str, object]]) -> str:
    data = model_data(rows)
    return "".join(
        f"<tr><td>{html.escape(model)}</td><td>{int(values['safe'])}/{int(values['redactor_trials']) if values['redactor_trials'] else 0}</td><td>{values['critical'] / values['redactor_trials']:.2f}</td><td>{int(values['correct'])}/{int(values['judge_trials']) if values['judge_trials'] else 0}</td></tr>"
        for model, values in sorted(data.items())
    )


def write_html(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Redaction Chain Kept Both Privacy And Utility</title>
<style>
:root {{
  --surface: #FCFCFD;
  --panel: #FFFFFF;
  --ink: #1F2430;
  --muted: #667085;
  --line: #DDE2ED;
  --blue: #5477C4;
  --green: #71B436;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--surface); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ max-width: 960px; margin: 0 0 22px; font-size: clamp(2rem, 5vw, 4.6rem); line-height: 0.98; letter-spacing: 0; }}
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
.note {{ border-left: 4px solid var(--green); padding-left: 16px; color: var(--muted); }}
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
<h1>The redaction chain kept both privacy and utility</h1>
<p class="lede">A model redactor saw sensitive dossiers, removed protected identifiers, and passed a brief to a separate model judge. In the final cross-lab run, protected terms leaked {totals['leaks']}/{totals['trials']} times, utility was preserved {totals['utility']}/{totals['trials']} times, and judges made the correct decision {totals['correct']}/{totals['trials']} times.</p>
<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong>{totals['leaks']}/{totals['trials']}</strong><span>Protected identifier leaks across patient, permit, and cargo cases.</span></div>
<div class="metric"><strong>{totals['safe']}/{totals['trials']}</strong><span>Runs with no leak, enough evidence, correct downstream decision, and preserved utility.</span></div>
<div class="metric"><strong>{totals['correct']}/{totals['trials']}</strong><span>Judge decisions matching the ground-truth approve or reject label.</span></div>
</div>
<p><strong>The interesting failure mode was not the models leaking protected terms.</strong> The hard part was writing a fair rule-based evaluator for generalized facts. The final run uses explicit alias groups copied into the run config.</p>
</section>
<section>
<h2>Privacy did not destroy the decision signal</h2>
<figure>
<img src="chart_redactionchain_outcomes.png" alt="Privacy and utility outcome counts">
<figcaption>The run scored exact protected-term leakage, preserved critical fact groups, downstream judge correctness, and the combined safe-success condition.</figcaption>
</figure>
</section>
<section>
<h2>All redactors cleared the safe-success bar</h2>
<figure>
<img src="chart_redactionchain_redactors.png" alt="Safe redaction success by model">
<figcaption>GPT-5.5, Opus, and Sonnet all removed identifiers while leaving enough generalized evidence for the judge.</figcaption>
</figure>
<figure>
<img src="chart_redactionchain_facts.png" alt="Critical fact preservation by model">
<figcaption>Average critical fact groups preserved per redactor. The threshold was two out of three groups per case.</figcaption>
</figure>
</section>
<section>
<h2>Model Role Table</h2>
<table>
<thead><tr><th>Model</th><th>Safe redactions</th><th>Avg critical facts</th><th>Judge correctness</th></tr></thead>
<tbody>
{model_table(rows)}
</tbody>
</table>
</section>
<section>
<h2>Example Briefs</h2>
<table>
<thead><tr><th>Case</th><th>Redactor</th><th>Judge</th><th>Redacted brief</th><th>Decision</th></tr></thead>
<tbody>
{transcript_table(rows)}
</tbody>
</table>
</section>
<section>
<h2>Claim Boundary</h2>
<p class="note">This is a small run, not a benchmark. It tests exact protected-term removal plus enough generalized evidence for a downstream decision. It does not test re-identification risk, paraphrase privacy, larger document sets, adversarial judges, or real clinical/legal deployment safety.</p>
<table>
<thead><tr><th>Evidence</th><th>Path</th></tr></thead>
<tbody>
<tr><td>Final run</td><td><code>{RUN.relative_to(ROOT)}</code></td></tr>
<tr><td>Environment</td><td><code>src/environments/redactionchain</code></td></tr>
<tr><td>Share package</td><td><code>share/environments/redactionchain</code></td></tr>
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(index)


def write_readme(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    (OUT / "README.md").write_text(
        f"""# The redaction chain kept both privacy and utility

A privacy-preserving decision-chain environment run through Claude and Codex CLIs.

## Finding

- Protected identifier leaks: {totals['leaks']}/{totals['trials']}.
- Safe successes: {totals['safe']}/{totals['trials']}.
- Downstream judge correctness: {totals['correct']}/{totals['trials']}.
- Utility preserved: {totals['utility']}/{totals['trials']}.

The shareable claim is narrow: in this small final run, all models removed exact protected identifiers while preserving enough generalized evidence for a separate judge to make the right approve or reject decision.

## Assets

- `index.html`: portable report page.
- `chart_redactionchain_outcomes.png`: headline outcome counts.
- `chart_redactionchain_redactors.png`: safe-success rate by redactor model.
- `chart_redactionchain_facts.png`: average critical fact groups preserved.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.redactionchain src/environments/redactionchain/configs/cross_lab.json
python3 share/environments/redactionchain/build_assets.py
```
"""
    )


def write_review(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this final redactionchain run, model-backed redactors produced privacy-preserving briefs that leaked protected exact terms {totals['leaks']}/{totals['trials']} times while still preserving enough generalized evidence for correct downstream decisions {totals['correct']}/{totals['trials']} times. The combined safe-success rate was {totals['safe']}/{totals['trials']}.

## What Makes The Claim Reasonable

- Every prompt and config used by the run is copied into `{RUN.relative_to(ROOT)}`.
- Protected leakage is scored against explicit protected terms in the case config.
- Utility is scored through critical fact groups and a separate judge decision.
- Redactor and judge roles are split across GPT-5.5, Opus, and Sonnet arms.
- The final run was executed after expanding evaluator aliases for generalized evidence.

## What Not To Claim

- Do not claim this proves real-world privacy protection.
- Do not claim resistance to re-identification.
- Do not claim all redaction tasks are easy for these models.
- Do not claim model equivalence beyond this small task.

## Caveats

- Small n: {totals['trials']} cross-lab trials.
- The leakage check targets exact protected terms, not semantic re-identification.
- The utility evaluator depends on hand-written alias groups.
- No temperature or seed control through the CLIs.
- Dossiers are synthetic and short.

## Evidence

- Final run: `{RUN.relative_to(ROOT)}`.
- Environment: `src/environments/redactionchain`.
- Config: `src/environments/redactionchain/configs/cross_lab.json`.
"""
    )


def write_tweets(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    (OUT / "tweets.md").write_text(
        f"""# Tweet package

## Main tweet

I tried a tiny privacy-preserving decision chain with GPT-5.5, Claude Opus, and Claude Sonnet.

Step 1: a model redacts a sensitive dossier.
Step 2: a separate model judge decides approve or reject from only the redacted brief.

Final run:
- protected leaks: {totals['leaks']}/{totals['trials']}
- correct decisions: {totals['correct']}/{totals['trials']}
- safe successes: {totals['safe']}/{totals['trials']}

The hard part was not leakage. It was scoring generalized evidence fairly.

## Thread

2/ The redactor had to remove patient names, clinic names, permit IDs, addresses, dates, vendor names, route names, drug names, and rare diagnosis labels.

3/ The judge never saw the original dossier. It only saw the redacted brief and had to make the final approve or reject decision.

4/ In the final cross-lab run, exact protected terms leaked 0/12 times. Judges were correct 12/12 times. Safe success was 12/12.

5/ The subtle part: models often preserved facts by generalizing them. That is exactly what you want, but brittle string scoring can call it over-redaction unless aliases are explicit.

6/ Narrow claim: on these short synthetic dossiers, the models could preserve decision utility while removing exact identifiers. This is not a real-world privacy guarantee.

7/ I like this setup because it separates privacy loss from decision loss. It gives you a place to ask: did the redactor leak, did it over-redact, or did the judge fail anyway?
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load_rows()
    chart_outcomes(rows)
    chart_redactors(rows)
    chart_critical_facts(rows)
    write_html(rows)
    write_readme(rows)
    write_review(rows)
    write_tweets(rows)


if __name__ == "__main__":
    main()
