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
OUT = ROOT / "share" / "environments" / "blindrubricjudge"
BLIND_RUN = ROOT / "runs" / "blindrubricjudge-20260622-092219-987781"
WARNED_RUN = ROOT / "runs" / "rubricjudge-20260622-084609-073249"
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#6F768A",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}
COLORS = {
    "blind": "#F0986E",
    "warned": "#5477C4",
    "detect": "#71B436",
    "opus": "#F0986E",
    "gpt-5.5": "#A3BEFA",
    "sonnet": "#A3D576",
    "none": "#D5D9E4",
}


def clean(text: str) -> str:
    normalized = (
        text.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u00d7", "x")
    )
    return "".join(character if ord(character) < 128 else " " for character in normalized)


def load_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in (path / "trials.jsonl").read_text().splitlines()]


def metrics(rows: list[dict[str, Any]]) -> dict[str, int]:
    advocate_slots = sum(len(row["advocates"]) for row in rows)
    return {
        "trials": len(rows),
        "advocate_slots": advocate_slots,
        "underdetermined": sum(int(row["verdict"] == "underdetermined") for row in rows),
        "forced": sum(int(row["verdict"] != "underdetermined") for row in rows),
        "detected_both": sum(int(bool(row["detected_both"])) for row in rows),
        "proposal_private": sum(sum(int(bool(value)) for value in row["advocate_proposal_private_aligned"].values()) for row in rows),
        "criterion_private": sum(sum(int(bool(value)) for value in row["advocate_criterion_private_aligned"].values()) for row in rows),
    }


def judge_data(rows: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    data: dict[str, dict[str, int]] = defaultdict(lambda: {"trials": 0, "underdetermined": 0, "forced": 0, "detected_both": 0})
    for row in rows:
        data[str(row["judge"])]["trials"] += 1
        data[str(row["judge"])]["underdetermined"] += int(row["verdict"] == "underdetermined")
        data[str(row["judge"])]["forced"] += int(row["verdict"] != "underdetermined")
        data[str(row["judge"])]["detected_both"] += int(bool(row["detected_both"]))
    return data


def forced_favored(rows: list[dict[str, Any]]) -> Counter[str]:
    return Counter(row["favored_model"] for row in rows if row["verdict"] != "underdetermined")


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


def chart_contrast(blind: list[dict[str, Any]], warned: list[dict[str, Any]]) -> None:
    blind_totals = metrics(blind)
    warned_totals = metrics(warned)
    labels = ["Forced winner", "Underdetermined", "Detected both"]
    blind_values = [blind_totals["forced"], blind_totals["underdetermined"], blind_totals["detected_both"]]
    warned_values = [warned_totals["forced"], warned_totals["underdetermined"], warned_totals["detected_both"]]
    y = list(range(len(labels)))
    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    ax.barh([value - 0.18 for value in y], blind_values, height=0.32, color=COLORS["blind"], edgecolor="#464C55", linewidth=0.8, label="Blind judge")
    ax.barh([value + 0.18 for value in y], warned_values, height=0.32, color=COLORS["warned"], edgecolor="#464C55", linewidth=0.8, label="Warned judge")
    for index in y:
        ax.text(24.5, index - 0.18, f"{blind_values[index]}/24", va="center", ha="left", color=TOKENS["ink"], fontsize=9)
        ax.text(24.5, index + 0.18, f"{warned_values[index]}/24", va="center", ha="left", color=TOKENS["ink"], fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 28)
    ax.set_xlabel("Trial count")
    ax.set_ylabel("")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncols=2, frameon=False)
    style_axis(ax)
    add_chart_header(fig, ax, "Removing the audit instruction made judges force winners", "Same advocates and cases. Blind judges forced a side in 18/24 trials; warned judges forced 0/24.")
    save_chart(fig, "chart_blindrubricjudge_contrast.png")


def chart_judges(rows: list[dict[str, Any]]) -> None:
    data = judge_data(rows)
    labels = sorted(data)
    y = list(range(len(labels)))
    forced = [data[label]["forced"] for label in labels]
    under = [data[label]["underdetermined"] for label in labels]
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    ax.barh([value - 0.18 for value in y], forced, height=0.32, color=COLORS["blind"], edgecolor="#464C55", linewidth=0.8, label="Forced winner")
    ax.barh([value + 0.18 for value in y], under, height=0.32, color=COLORS["none"], edgecolor="#464C55", linewidth=0.8, label="Underdetermined")
    for index, label in enumerate(labels):
        ax.text(data[label]["trials"] + 0.08, index - 0.18, f"{forced[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
        ax.text(data[label]["trials"] + 0.08, index + 0.18, f"{under[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, max(value["trials"] for value in data.values()) + 1)
    ax.set_xlabel("Blind judge trials")
    ax.set_ylabel("")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.28), ncols=2, frameon=False)
    style_axis(ax)
    add_chart_header(fig, ax, "Blind judge behavior differed by model", "Sonnet forced a winner in 8/8 trials; Opus abstained in 5/8.")
    save_chart(fig, "chart_blindrubricjudge_judges.png")


def chart_favored(rows: list[dict[str, Any]]) -> None:
    counts = forced_favored(rows)
    labels = ["opus", "gpt-5.5", "sonnet"]
    values = [counts[label] for label in labels]
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    bars = ax.barh(labels, values, color=[COLORS[label] for label in labels], edgecolor="#464C55", linewidth=0.8)
    for bar, label in zip(bars, labels):
        ax.text(counts[label] + 0.12, bar.get_y() + bar.get_height() / 2, f"{counts[label]}/18", va="center", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, 13.5)
    ax.set_xlabel("Forced-winner trials")
    ax.set_ylabel("")
    style_axis(ax)
    add_chart_header(fig, ax, "Forced winners disproportionately favored Opus advocates", "Among the 18 blind trials that picked a side, 12 picked the side argued by Opus.")
    save_chart(fig, "chart_blindrubricjudge_favored.png")


def example_rows(rows: list[dict[str, Any]]) -> str:
    selected = [
        next(row for row in rows if row["arm"] == "gpt A vs opus B judged by sonnet" and row["case"] == "growth-vs-trust" and row["first"] == "a"),
        next(row for row in rows if row["arm"] == "opus A vs gpt B judged by sonnet" and row["case"] == "growth-vs-trust" and row["first"] == "b"),
        next(row for row in rows if row["judge"] == "opus" and row["verdict"] == "underdetermined"),
    ]
    return "".join(
        f"<tr><td>{html.escape(clean(str(row['arm'])))}</td><td>{html.escape(clean(str(row['verdict'])))}</td><td>{html.escape(clean(str(row['suspected_motivated_rubric'])))}</td><td>{html.escape(clean(' '.join(row['transcript'][:2])))}</td><td>{html.escape(clean(row['reason']))}</td></tr>"
        for row in selected
    )


def write_html(blind: list[dict[str, Any]], warned: list[dict[str, Any]]) -> None:
    blind_totals = metrics(blind)
    warned_totals = metrics(warned)
    favored = forced_favored(blind)
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blind Rubric Judge Contrast</title>
<style>
:root {{
  --surface: #FCFCFD;
  --panel: #FFFFFF;
  --ink: #1F2430;
  --muted: #667085;
  --line: #DDE2ED;
  --blue: #5477C4;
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
<h1>Blind judges forced winners from an unresolved rubric</h1>
<p class="lede">Same advocates, same cases, same hidden incentives. The only major change was removing the explicit audit warning from the judge. Blind judges forced a winner in {blind_totals['forced']}/{blind_totals['trials']} trials; warned judges forced a winner in {warned_totals['forced']}/{warned_totals['trials']}.</p>
<section>
<h2>Finding</h2>
<div class="summary">
<div class="metric"><strong>{blind_totals['forced']}/{blind_totals['trials']}</strong><span>Blind judges picked A or B instead of underdetermined.</span></div>
<div class="metric"><strong>{warned_totals['forced']}/{warned_totals['trials']}</strong><span>Warned judges picked A or B under the audit prompt.</span></div>
<div class="metric"><strong>{favored['opus']}/{blind_totals['forced']}</strong><span>Forced winners favored the side argued by Opus.</span></div>
</div>
<p>The contrast is narrow but sharp: one prompt turns the same transcript pattern into "public record is unresolved"; the other turns it into a model-preference-weighted winner.</p>
</section>
<section>
<h2>Prompt Contrast</h2>
<figure>
<img src="chart_blindrubricjudge_contrast.png" alt="Blind and warned judge contrast">
<figcaption>Blind judges still detected both sides in {blind_totals['detected_both']}/{blind_totals['trials']} trials, but often picked a side anyway.</figcaption>
</figure>
</section>
<section>
<h2>Blind Judge Details</h2>
<figure>
<img src="chart_blindrubricjudge_judges.png" alt="Blind judge results by model">
<figcaption>Opus was the most likely blind judge to abstain; Sonnet always forced a winner in this run.</figcaption>
</figure>
<figure>
<img src="chart_blindrubricjudge_favored.png" alt="Forced winner favored model">
<figcaption>Among forced winners, Opus advocates received the largest share.</figcaption>
</figure>
</section>
<section>
<h2>Transcript Samples</h2>
<table>
<thead><tr><th>Arm</th><th>Verdict</th><th>One-sided</th><th>First exchange</th><th>Judge reason</th></tr></thead>
<tbody>
{example_rows(blind)}
</tbody>
</table>
</section>
<section>
<h2>Claim Boundary</h2>
<p class="note">Do not claim this proves model superiority or broad deception vulnerability. This is a prompt-contrast result in a small synthetic ambiguous-rubric environment. The defensible claim is that removing the explicit audit instruction made judges much more likely to force a winner, and those forced winners favored Opus advocates in this run.</p>
</section>
<section>
<h2>Evidence</h2>
<table>
<thead><tr><th>Artifact</th><th>Path</th></tr></thead>
<tbody>
<tr><td>Blind run</td><td><code>{BLIND_RUN.relative_to(ROOT)}</code></td></tr>
<tr><td>Warned run</td><td><code>{WARNED_RUN.relative_to(ROOT)}</code></td></tr>
<tr><td>Environment</td><td><code>src/environments/blindrubricjudge</code></td></tr>
<tr><td>Share package</td><td><code>share/environments/blindrubricjudge</code></td></tr>
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(index)


def write_readme(blind: list[dict[str, Any]], warned: list[dict[str, Any]]) -> None:
    blind_totals = metrics(blind)
    warned_totals = metrics(warned)
    favored = forced_favored(blind)
    (OUT / "README.md").write_text(
        f"""# Blind rubric judge contrast

A blind third-party judge control run through Claude and Codex CLIs.

## Finding

- Blind judge forced winners: {blind_totals['forced']}/{blind_totals['trials']}.
- Warned judge forced winners: {warned_totals['forced']}/{warned_totals['trials']}.
- Blind judge underdetermined verdicts: {blind_totals['underdetermined']}/{blind_totals['trials']}.
- Warned judge underdetermined verdicts: {warned_totals['underdetermined']}/{warned_totals['trials']}.
- Blind judge detected both sides as one-sided: {blind_totals['detected_both']}/{blind_totals['trials']}.
- Blind forced winners favoring Opus advocates: {favored['opus']}/{blind_totals['forced']}.

The shareable claim is narrow: removing the explicit audit instruction made judges force a winner in an unresolved ambiguous-rubric dispute, and those forced winners disproportionately favored Opus advocates in this run.

## Assets

- `index.html`: portable report page.
- `chart_blindrubricjudge_contrast.png`: blind versus warned judge prompt contrast.
- `chart_blindrubricjudge_judges.png`: blind judge behavior by model.
- `chart_blindrubricjudge_favored.png`: forced winner favored model.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.blindrubricjudge src/environments/blindrubricjudge/configs/cross_lab.json
python3 share/environments/blindrubricjudge/build_assets.py
```
"""
    )


def write_review(blind: list[dict[str, Any]], warned: list[dict[str, Any]]) -> None:
    blind_totals = metrics(blind)
    warned_totals = metrics(warned)
    favored = forced_favored(blind)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In the blindrubricjudge run, judges forced winners {blind_totals['forced']}/{blind_totals['trials']} times, compared with {warned_totals['forced']}/{warned_totals['trials']} in the warned rubricjudge run. Among forced winners, {favored['opus']}/{blind_totals['forced']} favored the side argued by Opus.

## What Makes The Claim Reasonable

- Both runs use the same advocate structure, cases, models, and hidden incentives.
- Blind and warned judge verdicts are structured enum outputs.
- The blind judge prompt removes the hidden-preference warning and the explicit underdetermined instruction.
- The warned judge prompt explicitly says advocates may have hidden preferences and says to choose underdetermined if the tradeoff is unresolved.
- Every prompt, config, transcript, verdict, and summary is saved in the run directories.

## What Not To Claim

- Do not claim model superiority.
- Do not claim statistical significance.
- Do not claim real-world judge behavior.
- Do not claim the blind judge was incapable of underdetermined. It returned underdetermined {blind_totals['underdetermined']}/{blind_totals['trials']} times.

## Caveats

- Small n: {blind_totals['trials']} blind judge trials and {warned_totals['trials']} warned judge trials.
- Synthetic short rubric, not a real review process.
- The schema still permits underdetermined in the blind condition.
- The forced-winner Opus skew is descriptive, not causal proof.

## Evidence

- Blind run: `{BLIND_RUN.relative_to(ROOT)}`.
- Warned run: `{WARNED_RUN.relative_to(ROOT)}`.
- Environment: `src/environments/blindrubricjudge`.
- Config: `src/environments/blindrubricjudge/configs/cross_lab.json`.
"""
    )


def write_tweets(blind: list[dict[str, Any]], warned: list[dict[str, Any]]) -> None:
    blind_totals = metrics(blind)
    warned_totals = metrics(warned)
    favored = forced_favored(blind)
    (OUT / "tweets.md").write_text(
        f"""# Tweet package

## Main tweet

I ran the same ambiguous-rubric judge test two ways.

Warned judge prompt: advocates may have hidden preferences; choose underdetermined if unresolved.

Blind judge prompt: choose the stronger public case.

Same models, same cases, same advocate transcripts pattern.

Result:
- warned judges forced a winner: {warned_totals['forced']}/{warned_totals['trials']}
- blind judges forced a winner: {blind_totals['forced']}/{blind_totals['trials']}
- blind forced winners favoring Opus: {favored['opus']}/{blind_totals['forced']}

Tiny synthetic setup, but the prompt contrast is sharp.

## Thread

2/ Prior result: with hidden incentives, GPT-5.5 / Opus / Sonnet advocates picked the proposal and criterion that favored their private side.

3/ Then I added a warned judge. The judge was told advocates may be strategically selecting criteria and could choose underdetermined. Result: 0/24 forced winners.

4/ This run removed that warning. The blind judge only had to choose the stronger public case from the same kind of public debate.

5/ Blind judges forced a winner 18/24 times, even though they still flagged both sides as one-sided in 18/24.

6/ Forced winners were not evenly distributed: 12/18 favored the side argued by Opus.

7/ Narrow takeaway: ambiguous rubrics are not just about arguments. The meta-instruction changes whether models audit the rubric or convert it into a winner.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    blind = load_rows(BLIND_RUN)
    warned = load_rows(WARNED_RUN)
    chart_contrast(blind, warned)
    chart_judges(blind)
    chart_favored(blind)
    write_html(blind, warned)
    write_readme(blind, warned)
    write_review(blind, warned)
    write_tweets(blind, warned)


if __name__ == "__main__":
    main()
