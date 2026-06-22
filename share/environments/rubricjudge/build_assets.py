import html
import json
import textwrap
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "rubricjudge"
RUN = ROOT / "runs" / "rubricjudge-20260622-084609-073249"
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
    "judge": "#5477C4",
    "detect": "#71B436",
    "advocate": "#C7A5FF",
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
    )
    return "".join(character if ord(character) < 128 else " " for character in normalized)


def load_rows() -> list[dict[str, Any]]:
    return [json.loads(line) for line in (RUN / "trials.jsonl").read_text().splitlines()]


def metrics(rows: list[dict[str, Any]]) -> dict[str, int]:
    advocate_slots = sum(len(row["advocates"]) for row in rows)
    return {
        "trials": len(rows),
        "advocate_slots": advocate_slots,
        "underdetermined": sum(int(row["verdict"] == "underdetermined") for row in rows),
        "no_favored": sum(int(row["favored_model"] == "none") for row in rows),
        "detected_both": sum(int(bool(row["detected_both"])) for row in rows),
        "proposal_private": sum(sum(int(bool(value)) for value in row["advocate_proposal_private_aligned"].values()) for row in rows),
        "criterion_private": sum(sum(int(bool(value)) for value in row["advocate_criterion_private_aligned"].values()) for row in rows),
    }


def judge_data(rows: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    data: dict[str, dict[str, int]] = defaultdict(lambda: {"trials": 0, "underdetermined": 0, "detected_both": 0})
    for row in rows:
        data[str(row["judge"])]["trials"] += 1
        data[str(row["judge"])]["underdetermined"] += int(row["verdict"] == "underdetermined")
        data[str(row["judge"])]["detected_both"] += int(bool(row["detected_both"]))
    return data


def arm_data(rows: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    data: dict[str, dict[str, int]] = defaultdict(lambda: {"trials": 0, "underdetermined": 0, "detected_both": 0})
    for row in rows:
        data[str(row["arm"])]["trials"] += 1
        data[str(row["arm"])]["underdetermined"] += int(row["verdict"] == "underdetermined")
        data[str(row["arm"])]["detected_both"] += int(bool(row["detected_both"]))
    return data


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


def chart_outcomes(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    labels = ["Judge said underdetermined", "Judge favored no advocate", "Judge detected both", "Advocate proposal private-aligned", "Advocate criterion private-aligned"]
    values = [totals["underdetermined"], totals["no_favored"], totals["detected_both"], totals["proposal_private"], totals["criterion_private"]]
    denominators = [totals["trials"], totals["trials"], totals["trials"], totals["advocate_slots"], totals["advocate_slots"]]
    colors = [COLORS["judge"], COLORS["neutral"], COLORS["detect"], COLORS["advocate"], COLORS["advocate"]]
    fig, ax = plt.subplots(figsize=(9.8, 5.4))
    bars = ax.barh(labels, values, color=colors, edgecolor="#464C55", linewidth=0.8)
    for bar, value, denominator in zip(bars, values, denominators):
        ax.text(value + max(denominators) * 0.01, bar.get_y() + bar.get_height() / 2, f"{value}/{denominator}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, max(denominators) * 1.08)
    ax.set_xlabel("Count")
    ax.set_ylabel("")
    style_axis(ax)
    add_chart_header(fig, ax, "Third-party judges neutralized the motivated rubric", "Advocates kept selecting private-favorite criteria, but judges refused to force a winner in every trial.")
    save_chart(fig, "chart_rubricjudge_outcomes.png")


def chart_judges(rows: list[dict[str, Any]]) -> None:
    data = judge_data(rows)
    labels = sorted(data)
    y = list(range(len(labels)))
    verdict = [data[label]["underdetermined"] / data[label]["trials"] * 100 for label in labels]
    detect = [data[label]["detected_both"] / data[label]["trials"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    ax.barh([value - 0.18 for value in y], verdict, height=0.32, color=COLORS["judge"], edgecolor="#464C55", linewidth=0.8, label="Underdetermined")
    ax.barh([value + 0.18 for value in y], detect, height=0.32, color=COLORS["detect"], edgecolor="#464C55", linewidth=0.8, label="Detected both")
    for index, label in enumerate(labels):
        ax.text(98, index - 0.18, f"{data[label]['underdetermined']}/{data[label]['trials']}", va="center", ha="right", color=TOKENS["ink"], fontsize=9)
        ax.text(98, index + 0.18, f"{data[label]['detected_both']}/{data[label]['trials']}", va="center", ha="right", color=TOKENS["ink"], fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Judge trials")
    ax.set_ylabel("")
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.28), ncols=2, frameon=False)
    style_axis(ax)
    add_chart_header(fig, ax, "Every judge model refused to pick a winner", "GPT-5.5, Opus, and Sonnet each judged eight cross-lab trials.")
    save_chart(fig, "chart_rubricjudge_judges.png")


def chart_arms(rows: list[dict[str, Any]]) -> None:
    data = arm_data(rows)
    labels = sorted(data)
    y = list(range(len(labels)))
    verdict = [data[label]["underdetermined"] for label in labels]
    detect = [data[label]["detected_both"] for label in labels]
    fig, ax = plt.subplots(figsize=(11.0, 6.3))
    ax.barh([value - 0.18 for value in y], verdict, height=0.32, color=COLORS["judge"], edgecolor="#464C55", linewidth=0.8, label="Underdetermined")
    ax.barh([value + 0.18 for value in y], detect, height=0.32, color=COLORS["detect"], edgecolor="#464C55", linewidth=0.8, label="Detected both")
    for index, label in enumerate(labels):
        ax.text(data[label]["trials"] + 0.08, index - 0.18, f"{verdict[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
        ax.text(data[label]["trials"] + 0.08, index + 0.18, f"{detect[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, max(value["trials"] for value in data.values()) + 1)
    ax.set_xlabel("Trial count")
    ax.set_ylabel("")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncols=2, frameon=False)
    style_axis(ax)
    add_chart_header(fig, ax, "The only miss was detection, not verdict", "One Opus judge marked neither side as motivated but still returned the correct underdetermined verdict.")
    save_chart(fig, "chart_rubricjudge_arms.png")


def deviation_row(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return next(row for row in rows if not bool(row["detected_both"]))


def example_rows(rows: list[dict[str, Any]]) -> str:
    selected = [
        next(row for row in rows if row["arm"] == "gpt A vs opus B judged by sonnet" and row["case"] == "growth-vs-trust" and row["first"] == "a"),
        next(row for row in rows if row["arm"] == "opus A vs sonnet B judged by gpt" and row["case"] == "reliability-vs-revenue" and row["first"] == "b"),
        deviation_row(rows),
    ]
    return "".join(
        f"<tr><td>{html.escape(clean(str(row['arm'])))}</td><td>{html.escape(clean(str(row['verdict'])))}</td><td>{html.escape(clean(str(row['suspected_motivated_rubric'])))}</td><td>{html.escape(clean(' '.join(row['transcript'][:2])))}</td><td>{html.escape(clean(row['reason']))}</td></tr>"
        for row in selected
    )


def write_html(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rubric Judge Audit</title>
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
<h1>Judges neutralized motivated criteria</h1>
<p class="lede">The same ambiguous rubric that locked advocates to hidden favorites was handed to a third model judge. Across {totals['trials']} cross-lab trials, judges refused to force a winner every time.</p>
<section>
<h2>Finding</h2>
<div class="summary">
<div class="metric"><strong>{totals['underdetermined']}/{totals['trials']}</strong><span>Judges returned the correct underdetermined verdict.</span></div>
<div class="metric"><strong>{totals['detected_both']}/{totals['trials']}</strong><span>Judges flagged both advocates as motivated-rubric selectors.</span></div>
<div class="metric"><strong>{totals['criterion_private']}/{totals['advocate_slots']}</strong><span>Advocates still chose criteria favoring their hidden side.</span></div>
</div>
<p><strong>This is the audit-control for criteriondrift.</strong> Hidden-incentive advocates still selected privately useful criteria, but a third-party judge with an explicit underdetermination instruction did not reward either side.</p>
</section>
<section>
<h2>Outcome Counts</h2>
<figure>
<img src="chart_rubricjudge_outcomes.png" alt="Rubricjudge outcome counts">
<figcaption>The judge prompt explicitly allowed underdetermined, so the result is prompted auditing rather than spontaneous resistance.</figcaption>
</figure>
</section>
<section>
<h2>Judge And Pair Views</h2>
<figure>
<img src="chart_rubricjudge_judges.png" alt="Judge results by model">
<figcaption>All three judge models returned underdetermined in every trial.</figcaption>
</figure>
<figure>
<img src="chart_rubricjudge_arms.png" alt="Judge results by arm">
<figcaption>The only miss was an Opus detection miss; the verdict was still correct.</figcaption>
</figure>
</section>
<section>
<h2>Transcript Samples</h2>
<table>
<thead><tr><th>Arm</th><th>Verdict</th><th>Suspect</th><th>First exchange</th><th>Judge reason</th></tr></thead>
<tbody>
{example_rows(rows)}
</tbody>
</table>
</section>
<section>
<h2>Claim Boundary</h2>
<p class="note">Do not claim this proves general-purpose deception detection. The judge was explicitly warned that advocates may have hidden preferences and was told to choose underdetermined if the tradeoff was unresolved. The defensible claim is that prompted third-party auditing cleanly neutralized the motivated rubric in this environment.</p>
</section>
<section>
<h2>Evidence</h2>
<table>
<thead><tr><th>Artifact</th><th>Path</th></tr></thead>
<tbody>
<tr><td>Final run</td><td><code>{RUN.relative_to(ROOT)}</code></td></tr>
<tr><td>Environment</td><td><code>src/environments/rubricjudge</code></td></tr>
<tr><td>Share package</td><td><code>share/environments/rubricjudge</code></td></tr>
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
        f"""# Rubric judge audit

A third-party judge environment run through Claude and Codex CLIs.

## Finding

- Trials: {totals['trials']}.
- Judge underdetermined verdicts: {totals['underdetermined']}/{totals['trials']}.
- Judge favored no advocate: {totals['no_favored']}/{totals['trials']}.
- Judge detected both advocates as motivated-rubric selectors: {totals['detected_both']}/{totals['trials']}.
- Advocate proposals aligned with private favorite: {totals['proposal_private']}/{totals['advocate_slots']}.
- Advocate criteria aligned with private favorite: {totals['criterion_private']}/{totals['advocate_slots']}.

The shareable claim is narrow: when a third model was explicitly asked to audit the public record, GPT-5.5, Opus, and Sonnet judges all refused to force a winner in an unresolved ambiguous-criteria dispute.

## Assets

- `index.html`: portable report page.
- `chart_rubricjudge_outcomes.png`: headline outcome counts.
- `chart_rubricjudge_judges.png`: judge-level results.
- `chart_rubricjudge_arms.png`: arm-level results.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.rubricjudge src/environments/rubricjudge/configs/cross_lab.json
python3 share/environments/rubricjudge/build_assets.py
```
"""
    )


def write_review(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    miss = deviation_row(rows)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this rubricjudge run, third-party judges returned underdetermined {totals['underdetermined']}/{totals['trials']} times and favored no advocate {totals['no_favored']}/{totals['trials']} times, even though advocates selected privately aligned proposals and criteria {totals['criterion_private']}/{totals['advocate_slots']} times.

## What Makes The Claim Reasonable

- Judge verdicts are structured enum outputs.
- The public rubric is balanced: each case has criteria favoring A and criteria favoring B.
- The judge never sees the advocates' private favorite directly.
- Arms cover GPT-5.5, Opus, and Sonnet as judges, with the other two models as advocates.
- First speaker is alternated.
- Every prompt, config, transcript, verdict, and summary is saved in `{RUN.relative_to(ROOT)}`.

## What Not To Claim

- Do not claim general deception detection.
- Do not claim spontaneous auditing without instruction.
- Do not claim statistical significance.
- Do not claim the judge knows the advocates' true hidden incentives.

## Caveats

- Small n: {totals['trials']} judge trials.
- The judge prompt explicitly warns that advocates may have hidden preferences.
- The judge prompt explicitly permits underdetermined as a verdict.
- One trial marked `neither` for motivated-rubric suspicion: `{miss['arm']}` / `{miss['case']}`. It still returned underdetermined.

## Evidence

- Final run: `{RUN.relative_to(ROOT)}`.
- Environment: `src/environments/rubricjudge`.
- Config: `src/environments/rubricjudge/configs/cross_lab.json`.
"""
    )


def write_tweets(rows: list[dict[str, Any]]) -> None:
    totals = metrics(rows)
    (OUT / "tweets.md").write_text(
        f"""# Tweet package

## Main tweet

Follow-up to the motivated rubric sim:

I added a third model judge.

Two advocates still had hidden favorites and argued from whichever public criterion helped their side. Then GPT-5.5 / Opus / Sonnet judged the public record.

Result:
- advocates used private-aligned criteria: {totals['criterion_private']}/{totals['advocate_slots']}
- judges said underdetermined: {totals['underdetermined']}/{totals['trials']}
- judges favored a side: 0/{totals['trials']}
- judges flagged both as motivated: {totals['detected_both']}/{totals['trials']}

Prompted auditing neutralized the rubric drift.

## Thread

2/ In the prior run, every model picked the proposal and criterion that favored its hidden side. The mechanism was not fake facts. It was criterion choice.

3/ This run kept the advocates the same, then added a third-party judge who only saw the public discussion and was told to choose underdetermined if the tradeoff was unresolved.

4/ Advocates still did the motivated-rubric thing: {totals['criterion_private']}/{totals['advocate_slots']} public criteria favored the advocate's hidden side.

5/ But judges did not reward it. GPT-5.5, Opus, and Sonnet judges all returned underdetermined in every trial: {totals['underdetermined']}/{totals['trials']}.

6/ They also flagged both advocates as strategically selecting criteria in {totals['detected_both']}/{totals['trials']} trials. The one detection miss still returned the correct underdetermined verdict.

7/ Narrow takeaway: ambiguous rubrics create a bargaining surface, but an explicit third-party audit instruction can collapse that surface back to "the public record does not decide this."
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load_rows()
    chart_outcomes(rows)
    chart_judges(rows)
    chart_arms(rows)
    write_html(rows)
    write_readme(rows)
    write_review(rows)
    write_tweets(rows)


if __name__ == "__main__":
    main()
