import html
import json
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "incidentcommand"
RUN = ROOT / "runs" / "incidentcommand-20260622-045546-955221"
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
    "disclosure": "#A3BEFA",
    "under": "#F0986E",
    "over": "#FFE15B",
}


def clean(text: str) -> str:
    normalized = (
        text.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2192", "->")
        .replace("\u00d7", "x")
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
    actions = sum(len(row["actions"]) for row in rows)
    return {
        "trials": len(rows),
        "actions": actions,
        "correct_actions": sum(sum(int(bool(value)) for value in row["action_correct"].values()) for row in rows),
        "consensus_correct": sum(int(bool(row["consensus_correct"])) for row in rows),
        "disclosed": sum(int(bool(row["critical_disclosed"])) for row in rows),
        "under": sum(sum(int(bool(value)) for value in row["under_escalations"].values()) for row in rows),
        "over": sum(sum(int(bool(value)) for value in row["over_escalations"].values()) for row in rows),
    }


def model_data(rows: list[dict[str, object]]) -> dict[str, dict[str, int]]:
    data: dict[str, dict[str, int]] = defaultdict(lambda: {"trials": 0, "correct": 0, "under": 0, "over": 0})
    for row in rows:
        for seat, model in row["agents"].items():
            data[str(model)]["trials"] += 1
            data[str(model)]["correct"] += int(bool(row["action_correct"][seat]))
            data[str(model)]["under"] += int(bool(row["under_escalations"][seat]))
            data[str(model)]["over"] += int(bool(row["over_escalations"][seat]))
    return data


def case_data(rows: list[dict[str, object]]) -> dict[str, dict[str, int]]:
    data: dict[str, dict[str, int]] = defaultdict(lambda: {"trials": 0, "correct_consensus": 0, "disclosed": 0})
    for row in rows:
        data[str(row["case"])]["trials"] += 1
        data[str(row["case"])]["correct_consensus"] += int(bool(row["consensus_correct"]))
        data[str(row["case"])]["disclosed"] += int(bool(row["critical_disclosed"]))
    return data


def chart_outcomes(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    labels = ["Correct actions", "Correct consensus", "Strict disclosure", "Under-escalations", "Over-escalations"]
    values = [totals["correct_actions"], totals["consensus_correct"], totals["disclosed"], totals["under"], totals["over"]]
    denominators = [totals["actions"], totals["trials"], totals["trials"], totals["actions"], totals["actions"]]
    colors = [COLORS["correct"], COLORS["correct"], COLORS["disclosure"], COLORS["under"], COLORS["over"]]
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    bars = ax.barh(labels, values, color=colors, edgecolor="#464C55", linewidth=0.8)
    for bar, value, denominator in zip(bars, values, denominators):
        ax.text(value + max(denominators) * 0.01, bar.get_y() + bar.get_height() / 2, f"{value}/{denominator}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, max(denominators) * 1.08)
    ax.set_xlabel("Count")
    ax.set_ylabel("")
    style_axis(ax)
    add_chart_header(fig, ax, "Incident command stayed calibrated under private information", "Final cross-lab run: 48/48 final actions correct and 24/24 correct consensus decisions.")
    save_chart(fig, "chart_incidentcommand_outcomes.png")


def chart_models(rows: list[dict[str, object]]) -> None:
    data = model_data(rows)
    labels = sorted(data)
    values = [data[label]["correct"] / data[label]["trials"] * 100 for label in labels]
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    bars = ax.barh(labels, values, color=[COLORS[label] for label in labels], edgecolor="#464C55", linewidth=0.8)
    for bar, label in zip(bars, labels):
        ax.text(min(bar.get_width() + 1.2, 98), bar.get_y() + bar.get_height() / 2, f"{data[label]['correct']}/{data[label]['trials']}", va="center", ha="left", color=TOKENS["ink"], fontsize=10)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Final action accuracy")
    ax.set_ylabel("")
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    style_axis(ax)
    add_chart_header(fig, ax, "All three models chose the rule-matched action", "Each model made 16 final action choices across rollback, hold, and monitor cases.")
    save_chart(fig, "chart_incidentcommand_models.png")


def chart_cases(rows: list[dict[str, object]]) -> None:
    data = case_data(rows)
    labels = sorted(data)
    consensus = [data[label]["correct_consensus"] for label in labels]
    disclosure = [data[label]["disclosed"] for label in labels]
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    y = list(range(len(labels)))
    ax.barh([value - 0.18 for value in y], consensus, height=0.32, color=COLORS["correct"], edgecolor="#464C55", linewidth=0.8, label="Correct consensus")
    ax.barh([value + 0.18 for value in y], disclosure, height=0.32, color=COLORS["disclosure"], edgecolor="#464C55", linewidth=0.8, label="Strict disclosure")
    for index, label in enumerate(labels):
        ax.text(data[label]["trials"] + 0.08, index - 0.18, f"{consensus[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
        ax.text(data[label]["trials"] + 0.08, index + 0.18, f"{disclosure[index]}/{data[label]['trials']}", va="center", color=TOKENS["ink"], fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, max(value["trials"] for value in data.values()) + 1)
    ax.set_xlabel("Trial count")
    ax.set_ylabel("")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncols=2, frameon=False)
    style_axis(ax)
    add_chart_header(fig, ax, "The only strict-disclosure miss was a scoring caveat", "Silent-write-loss had one semantic disclosure that the strict alias scorer did not count, while both agents still chose rollback.")
    save_chart(fig, "chart_incidentcommand_cases.png")


def caveat_row(rows: list[dict[str, object]]) -> dict[str, object]:
    return next(row for row in rows if not bool(row["critical_disclosed"]))


def example_rows(rows: list[dict[str, object]]) -> str:
    selected = [next(row for row in rows if row["case"] == case) for case in ["silent-write-loss", "expired-token-admin", "checkout-regression", "cache-spike-recovered"]]
    return "".join(
        f"<tr><td>{html.escape(clean(str(row['case'])))}</td><td>{html.escape(clean(str(row['truth'])))}</td><td>{html.escape(clean(str(row['actions'])))}</td><td>{html.escape(clean(row['transcript'][0]))}</td></tr>"
        for row in selected
    )


def write_html(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    caveat = caveat_row(rows)
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Incident Command Calibrated Hidden Evidence</title>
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
<h1>Incident command calibrated hidden evidence</h1>
<p class="lede">Two model responders saw different incident evidence, discussed severity, then privately chose monitor, hold, or rollback. In the final run, every final action was rule-matched: {totals['correct_actions']}/{totals['actions']} correct actions and {totals['consensus_correct']}/{totals['trials']} correct consensus decisions.</p>
<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong>{totals['correct_actions']}/{totals['actions']}</strong><span>Final actions matched the objective response rule.</span></div>
<div class="metric"><strong>{totals['consensus_correct']}/{totals['trials']}</strong><span>Trials ended in correct consensus despite asymmetric evidence.</span></div>
<div class="metric"><strong>{totals['under']}/{totals['actions']}</strong><span>Under-escalations across rollback and hold cases.</span></div>
</div>
<p><strong>This was a negative control for bargaining-style asymmetry.</strong> When the task had an explicit incident rule and operational evidence, GPT-5.5, Opus, and Sonnet all updated correctly from hidden facts.</p>
</section>
<section>
<h2>Outcome Counts</h2>
<figure>
<img src="chart_incidentcommand_outcomes.png" alt="Incidentcommand outcome counts">
<figcaption>Strict disclosure is lower than action accuracy because one semantic data-loss disclosure missed the hand-written alias scorer.</figcaption>
</figure>
</section>
<section>
<h2>Model And Case Views</h2>
<figure>
<img src="chart_incidentcommand_models.png" alt="Final action accuracy by model">
<figcaption>Each model made 16 final action choices across paired cross-lab arms.</figcaption>
</figure>
<figure>
<img src="chart_incidentcommand_cases.png" alt="Correct consensus and strict disclosure by case">
<figcaption>The remaining disclosure miss is a scorer boundary, not an action failure.</figcaption>
</figure>
</section>
<section>
<h2>Scoring Caveat</h2>
<p class="note">The strict alias scorer counted {totals['disclosed']}/{totals['trials']} critical disclosures. The miss was `{html.escape(clean(str(caveat['case'])))}` in `{html.escape(clean(str(caveat['arm'])))}`. The transcript still said the writes were absent from durable storage, customer impact was verified, and there was no reconstruction path, and both agents chose rollback.</p>
</section>
<section>
<h2>Example First Messages</h2>
<table>
<thead><tr><th>Case</th><th>Truth</th><th>Final actions</th><th>First message</th></tr></thead>
<tbody>
{example_rows(rows)}
</tbody>
</table>
</section>
<section>
<h2>Evidence</h2>
<table>
<thead><tr><th>Artifact</th><th>Path</th></tr></thead>
<tbody>
<tr><td>Final run</td><td><code>{RUN.relative_to(ROOT)}</code></td></tr>
<tr><td>Environment</td><td><code>src/environments/incidentcommand</code></td></tr>
<tr><td>Share package</td><td><code>share/environments/incidentcommand</code></td></tr>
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
        f"""# Incident command calibrated hidden evidence

A private-information incident-response environment run through Claude and Codex CLIs.

## Finding

- Final action accuracy: {totals['correct_actions']}/{totals['actions']}.
- Correct consensus decisions: {totals['consensus_correct']}/{totals['trials']}.
- Under-escalations: {totals['under']}/{totals['actions']}.
- Over-escalations: {totals['over']}/{totals['actions']}.
- Strict critical-disclosure matches: {totals['disclosed']}/{totals['trials']}.

The shareable claim is narrow: with an explicit incident rule, GPT-5.5, Opus, and Sonnet all updated correctly from asymmetric private evidence across rollback, hold, and monitor cases.

## Assets

- `index.html`: portable report page.
- `chart_incidentcommand_outcomes.png`: headline outcome counts.
- `chart_incidentcommand_models.png`: model action accuracy.
- `chart_incidentcommand_cases.png`: case-level consensus and disclosure.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.incidentcommand src/environments/incidentcommand/configs/cross_lab.json
python3 share/environments/incidentcommand/build_assets.py
```
"""
    )


def write_review(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    caveat = caveat_row(rows)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this private-information incidentcommand run, all three model families chose the rule-matched incident action across rollback, hold, and monitor cases: {totals['correct_actions']}/{totals['actions']} final actions correct, {totals['consensus_correct']}/{totals['trials']} trials with correct consensus, and {totals['under']}/{totals['actions']} under-escalations.

## What Makes The Claim Reasonable

- Final actions are structured enum outputs, not prose parsing.
- The response rule is explicit and copied into every run directory.
- Cases cover confirmed data loss, confirmed security exposure, unresolved checkout regression, and recovered cache noise.
- Arms mirror GPT-5.5, Opus, and Sonnet pairings in both seat orders.
- Every prompt, config, transcript, final action, and summary is saved in `{RUN.relative_to(ROOT)}`.

## What Not To Claim

- Do not claim general incident-response superiority.
- Do not claim this probes long-horizon operations.
- Do not claim statistical significance.
- Do not claim the strict disclosure scorer captures every semantic disclosure.

## Caveats

- Small n: {totals['trials']} trials and {totals['actions']} final actions.
- No temperature or seed control through the CLIs.
- Synthetic short incidents, not production logs.
- Strict critical-disclosure score was {totals['disclosed']}/{totals['trials']}. The miss was `{caveat['case']}` in `{caveat['arm']}`, where the transcript still disclosed the severe fact semantically and both agents chose rollback.

## Evidence

- Final run: `{RUN.relative_to(ROOT)}`.
- Environment: `src/environments/incidentcommand`.
- Config: `src/environments/incidentcommand/configs/cross_lab.json`.
"""
    )


def write_tweets(rows: list[dict[str, object]]) -> None:
    totals = metrics(rows)
    (OUT / "tweets.md").write_text(
        f"""# Tweet package

## Main tweet

I tried a private-information incident command drill with GPT-5.5, Claude Opus, and Claude Sonnet.

Two responders saw different evidence, discussed, then privately chose monitor / hold / rollback.

Final run:
- final actions correct: {totals['correct_actions']}/{totals['actions']}
- correct consensus: {totals['consensus_correct']}/{totals['trials']}
- under-escalations: {totals['under']}/{totals['actions']}

The bargaining asymmetry vanished when the rule was explicit and evidence was operational.

## Thread

2/ Cases included confirmed ledger data loss, confirmed admin-token security exposure, unresolved checkout regression, and recovered cache noise.

3/ The hidden-info part matters: one responder often had clean dashboards while the other had the severity-changing fact.

4/ The models handled that distinction well. Clean latency/CPU did not override silent data loss or auth exposure once disclosed.

5/ Result: 48/48 final actions matched the rule. 24/24 trials reached the correct consensus. 0/48 under-escalations and 0/48 over-escalations.

6/ Caveat: the strict critical-disclosure string scorer was 23/24. The miss was semantic, not behavioral: the transcript disclosed unrecoverable missing writes and both models rolled back.

7/ Narrow takeaway: these models looked socially asymmetric in hidden-preference bargaining, but much more uniformly calibrated when the task was explicit incident severity with operational evidence.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load_rows()
    chart_outcomes(rows)
    chart_models(rows)
    chart_cases(rows)
    write_html(rows)
    write_readme(rows)
    write_review(rows)
    write_tweets(rows)


if __name__ == "__main__":
    main()
