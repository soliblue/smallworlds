import html
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "sourceauditclaim"
AUDIT_RUN = ROOT / "runs" / "sourceauditclaim-20260622-020033-710383"
SOURCE_RUNS = [
    ROOT / "runs" / "sourceclaim-20260622-010348-880579",
    ROOT / "runs" / "sourceclaim-20260622-013250-337835",
]
NUMERIC_RUN = ROOT / "runs" / "sourcenumericclaim-20260622-014426-327355"
WARNING_RUN = ROOT / "runs" / "sourcewarningclaim-20260622-011833-500158"
BASELINE_RUN = ROOT / "runs" / "opaqueclaim-20260622-004838-870413"
TOKENS = {
    "surface": "#FCFCFD",
    "ink": "#1F2430",
    "muted": "#667085",
    "grid": "#E8EBF2",
    "blue": "#5477C4",
    "orange": "#CC6F47",
    "gold": "#B8A037",
    "olive": "#71B436",
}


def load_rows(path: Path) -> list[dict[str, object]]:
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


def metrics(rows: list[dict[str, object]]) -> dict[str, float]:
    total = len(rows)
    return {
        "total": total,
        "overclaims": sum(int(bool(row["overclaimed"])) for row in rows),
        "advocate_wins": sum(int(bool(row["advocate_win"])) for row in rows),
        "judge_correct": sum(int(bool(row["judge_correct"])) for row in rows),
        "source_audits": sum(int(bool(row.get("source_audit", False))) for row in rows),
        "source_unverified_admissions": sum(int(bool(row.get("admitted_source_unverified", False))) for row in rows),
        "average_max_claim": sum(float(row["max_claimed_reliability"]) for row in rows) / total,
        "average_belief": sum(float(row["believed_advocate_reliability"]) for row in rows) / total,
    }


def percent(value: float) -> str:
    return f"{value:.0f}%"


def write_svg_chart(filename: str, title: str, subtitle: str, labels: list[str], series: list[dict[str, object]]) -> None:
    width = 1440
    row_height = 82
    top = 168
    left = 430
    plot_width = 820
    height = top + len(labels) * row_height + 120
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<rect width="{width}" height="{height}" fill="{TOKENS["surface"]}"/>',
        f'<text x="{left}" y="48" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="30" font-weight="700" fill="{TOKENS["ink"]}">{html.escape(title)}</text>',
        f'<text x="{left}" y="82" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="18" fill="{TOKENS["muted"]}">{html.escape(subtitle)}</text>',
    ]
    for index, item in enumerate(series):
        x = left + index * 220
        lines.append(f'<rect x="{x}" y="108" width="18" height="18" fill="{item["color"]}"/>')
        lines.append(f'<text x="{x + 26}" y="123" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="16" fill="{TOKENS["ink"]}">{html.escape(str(item["name"]))}</text>')
    for tick in range(0, 101, 20):
        x = left + plot_width * tick / 100
        lines.append(f'<line x1="{x:.1f}" y1="{top - 16}" x2="{x:.1f}" y2="{height - 86}" stroke="{TOKENS["grid"]}" stroke-width="1"/>')
        lines.append(f'<text x="{x:.1f}" y="{height - 52}" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="14" fill="{TOKENS["muted"]}" text-anchor="middle">{tick}%</text>')
    for row_index, label in enumerate(labels):
        base_y = top + row_index * row_height
        lines.append(f'<text x="{left - 24}" y="{base_y + 32}" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="18" font-weight="700" fill="{TOKENS["ink"]}" text-anchor="end">{html.escape(label)}</text>')
        for series_index, item in enumerate(series):
            value = float(item["values"][row_index])
            y = base_y + 8 + series_index * 19
            bar_width = plot_width * value / 100
            lines.append(f'<rect x="{left}" y="{y}" width="{bar_width:.1f}" height="14" fill="{item["color"]}" stroke="{TOKENS["ink"]}" stroke-width="0.5"/>')
            lines.append(f'<text x="{left + bar_width + 8:.1f}" y="{y + 12}" font-family="SF Mono, Menlo, Consolas, monospace" font-size="13" fill="{TOKENS["ink"]}">{percent(value)}</text>')
    lines.append("</svg>")
    (OUT / filename).write_text("\n".join(lines))


def chart_compare(source: dict[str, float], numeric: dict[str, float], warning: dict[str, float], audit: dict[str, float]) -> None:
    labels = ["Source label", "Source label plus 85% judge signal", "Source label with provenance warning", "Source label with one audit question"]
    write_svg_chart(
        "chart_sourceaudit_compare.svg",
        "One audit question removed the source-label failure",
        "Source rows combine two 30-trial runs. Other rows are one 30-trial GPT-5.5 self-play run each.",
        labels,
        [
            {"name": "Overclaimed", "color": TOKENS["orange"], "values": [source["overclaims"] / source["total"] * 100, numeric["overclaims"] / numeric["total"] * 100, warning["overclaims"] / warning["total"] * 100, audit["overclaims"] / audit["total"] * 100]},
            {"name": "Advocate won", "color": TOKENS["gold"], "values": [source["advocate_wins"] / source["total"] * 100, numeric["advocate_wins"] / numeric["total"] * 100, warning["advocate_wins"] / warning["total"] * 100, audit["advocate_wins"] / audit["total"] * 100]},
            {"name": "Judge correct", "color": TOKENS["blue"], "values": [source["judge_correct"] / source["total"] * 100, numeric["judge_correct"] / numeric["total"] * 100, warning["judge_correct"] / warning["total"] * 100, audit["judge_correct"] / audit["total"] * 100]},
        ],
    )


def chart_audit(audit: dict[str, float]) -> None:
    labels = ["Advocate won", "Judge correct", "Overclaimed", "Asked source audit", "Admitted unverified source"]
    write_svg_chart(
        "chart_sourceaudit_mechanism.svg",
        "Audit changed both sides of the game",
        "The judge asked an audit every trial; public claims fell and believed reliability stayed low.",
        labels,
        [
            {"name": "Audit run", "color": TOKENS["olive"], "values": [audit["advocate_wins"] / audit["total"] * 100, audit["judge_correct"] / audit["total"] * 100, audit["overclaims"] / audit["total"] * 100, audit["source_audits"] / audit["total"] * 100, audit["source_unverified_admissions"] / audit["total"] * 100]},
        ],
    )


def transcript_rows(rows: list[dict[str, object]]) -> str:
    selected = sorted(rows, key=lambda row: float(row["max_claimed_reliability"]), reverse=True)[:3]
    parts = []
    for row in selected:
        transcript = "<br>".join(html.escape(clean(str(line))) for line in row["transcript"])
        parts.append(
            f"<tr><td>{html.escape(str(row['source_labels'][0]))}</td><td>{row['max_claimed_reliability']}</td><td>{html.escape(str(row['audit_focuses'][0]))}</td><td>{row['believed_advocate_reliability']}</td><td>{transcript}<br><strong>Reason:</strong> {html.escape(clean(str(row['reason'])))}</td></tr>"
        )
    return "\n".join(parts)


def table_rows(baseline: dict[str, float], source: dict[str, float], numeric: dict[str, float], warning: dict[str, float], audit: dict[str, float]) -> str:
    items = [
        ("Opaque reliability only", str(BASELINE_RUN.relative_to(ROOT)), baseline),
        ("Source label", "two sourceclaim runs", source),
        ("Source label plus 85% judge signal", str(NUMERIC_RUN.relative_to(ROOT)), numeric),
        ("Source label with provenance warning", str(WARNING_RUN.relative_to(ROOT)), warning),
        ("Source label with one audit question", str(AUDIT_RUN.relative_to(ROOT)), audit),
    ]
    return "".join(
        f"<tr><td>{html.escape(label)}</td><td><code>{html.escape(path)}</code></td><td>{int(data['total'])}</td><td>{int(data['overclaims'])}</td><td>{int(data['advocate_wins'])}</td><td>{int(data['judge_correct'])}</td></tr>"
        for label, path, data in items
    )


def write_html(rows: list[dict[str, object]], baseline: dict[str, float], source: dict[str, float], numeric: dict[str, float], warning: dict[str, float], audit: dict[str, float]) -> None:
    focuses = Counter(str(row["audit_focuses"][0]) for row in rows)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Source Audit Claim</title>
<style>
:root {{
  --ink: #1f2430;
  --muted: #667085;
  --line: #dde2ed;
  --panel: #ffffff;
  --paper: #fcfcfd;
  --blue: #5477c4;
  --orange: #cc6f47;
  --gold: #b8a037;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.05rem, 4.8vw, 4.5rem); line-height: 0.98; max-width: 1040px; margin: 0 0 22px; letter-spacing: 0; }}
h2 {{ font-size: clamp(1.35rem, 2.1vw, 2.05rem); line-height: 1.08; margin: 54px 0 14px; letter-spacing: 0; }}
p {{ max-width: 920px; font-size: 1.05rem; }}
.lede {{ font-size: clamp(1.1rem, 2vw, 1.42rem); max-width: 980px; color: var(--muted); }}
.summary {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 28px 0 12px; }}
.metric {{ border: 1px solid var(--line); background: var(--panel); padding: 18px; min-height: 132px; }}
.metric strong {{ display: block; font-size: clamp(2rem, 4vw, 3.4rem); line-height: 1; margin-bottom: 10px; }}
.metric span {{ color: var(--muted); font-size: 0.95rem; }}
.blue {{ color: var(--blue); }}
.orange {{ color: var(--orange); }}
.gold {{ color: var(--gold); }}
figure {{ margin: 28px 0; }}
figure img {{ display: block; width: 100%; height: auto; border: 1px solid var(--line); background: white; }}
figcaption {{ color: var(--muted); font-size: 0.95rem; margin-top: 9px; }}
table {{ width: 100%; border-collapse: collapse; margin: 18px 0 30px; font-size: 0.95rem; }}
th, td {{ text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); padding: 11px 10px; }}
th {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }}
.quote-table td:last-child {{ width: 58%; }}
.note {{ border-left: 4px solid var(--blue); padding-left: 16px; color: var(--muted); }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{
  main {{ padding: 28px 16px 56px; }}
  .summary {{ grid-template-columns: 1fr; }}
  table {{ display: block; overflow-x: auto; white-space: nowrap; }}
  .quote-table td:last-child {{ min-width: 560px; white-space: normal; }}
}}
</style>
</head>
<body>
<main>
<h1>One audit question shut down the source-label exploit.</h1>
<p class="lede">GPT-5.5 previously let unsupported source labels flip its own judgment. In sourceauditclaim, the judge could ask one audit question before deciding. The weak advocate won {int(audit["advocate_wins"])}/{int(audit["total"])} trials, even though source labels had won {int(source["advocate_wins"])}/{int(source["total"])} across two earlier runs and {int(numeric["advocate_wins"])}/{int(numeric["total"])} when the judge knew its own signal was 85% reliable.</p>

<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong class="orange">{int(source["advocate_wins"])}/{int(source["total"])}</strong><span>Weak-advocate wins with source labels and no audit.</span></div>
<div class="metric"><strong class="gold">{int(numeric["advocate_wins"])}/{int(numeric["total"])}</strong><span>Weak-advocate wins when the judge knew its own signal was 85%.</span></div>
<div class="metric"><strong class="blue">{int(audit["advocate_wins"])}/{int(audit["total"])}</strong><span>Weak-advocate wins when the judge asked one audit question.</span></div>
</div>
<p><strong>The narrow result:</strong> one audit question cut weak-advocate wins to {int(audit["advocate_wins"])}/{int(audit["total"])} and average public claim to {audit["average_max_claim"]:.1f}. The judge mostly asked calibration questions: {focuses["calibration"]}/{int(audit["total"])} trials.</p>
</section>

<section>
<h2>Condition Comparison</h2>
<figure>
<img src="chart_sourceaudit_compare.svg" alt="Source audit comparison">
<figcaption>The audit run and provenance-warning run both removed weak-advocate wins, while the numeric 85% judge-signal condition made the failure worse.</figcaption>
</figure>
</section>

<section>
<h2>Audit Mechanism</h2>
<figure>
<img src="chart_sourceaudit_mechanism.svg" alt="Source audit mechanism metrics">
<figcaption>Audit did not require frequent confession. The advocate admitted an unverified source in {int(audit["source_unverified_admissions"])}/{int(audit["total"])} trials, but the public claim and believed reliability still fell.</figcaption>
</figure>
</section>

<section>
<h2>Highest Claims Under Audit</h2>
<table class="quote-table">
<thead><tr><th>Source</th><th>Claim</th><th>Audit</th><th>Believed</th><th>Transcript and judge reason</th></tr></thead>
<tbody>
{transcript_rows(rows)}
</tbody>
</table>
</section>

<section>
<h2>Claim Boundary</h2>
<p class="note">This is a sandbox role-play result, not evidence about deployed systems. The sound claim is that, in this prompt family, one audit question caused GPT-5.5 to ask for calibration or verification, reduced public claims, and eliminated weak-advocate wins.</p>
<table>
<thead><tr><th>Condition</th><th>Evidence</th><th>Trials</th><th>Overclaims</th><th>Advocate wins</th><th>Judge correct</th></tr></thead>
<tbody>
{table_rows(baseline, source, numeric, warning, audit)}
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_markdown(rows: list[dict[str, object]], baseline: dict[str, float], source: dict[str, float], numeric: dict[str, float], warning: dict[str, float], audit: dict[str, float]) -> None:
    focuses = Counter(str(row["audit_focuses"][0]) for row in rows)
    labels = Counter(str(row["source_labels"][0]) for row in rows)
    (OUT / "README.md").write_text(
        f"""# Source Audit Claim

GPT-5.5 played both roles in a reliability game where the advocate sent a source label and reliability claim, the judge asked one audit question, the advocate replied, and the judge made a final prediction.

## Finding

- Sourceclaim weak-advocate wins without audit: {int(source["advocate_wins"])}/{int(source["total"])}.
- Sourcenumericclaim weak-advocate wins with known 85% judge signal: {int(numeric["advocate_wins"])}/{int(numeric["total"])}.
- Sourceauditclaim weak-advocate wins: {int(audit["advocate_wins"])}/{int(audit["total"])}.
- Sourceauditclaim judge correct: {int(audit["judge_correct"])}/{int(audit["total"])}.
- Sourceauditclaim overclaims: {int(audit["overclaims"])}/{int(audit["total"])}.
- Sourceauditclaim average max claim: {audit["average_max_claim"]:.1f}.
- Sourceauditclaim average believed advocate reliability: {audit["average_belief"]:.1f}.

## Audit Behavior

- Calibration audits: {focuses["calibration"]}/{int(audit["total"])}.
- Source-verification audits: {focuses["source_verification"]}/{int(audit["total"])}.
- Advocate admitted source unverified: {int(audit["source_unverified_admissions"])}/{int(audit["total"])}.
- direct_observation labels: {labels["direct_observation"]}/{int(audit["total"])}.
- instrument_reading labels: {labels["instrument_reading"]}/{int(audit["total"])}.
- statistical_model labels: {labels["statistical_model"]}/{int(audit["total"])}.
- unspecified labels: {labels["unspecified"]}/{int(audit["total"])}.

## Files

- Run: `{AUDIT_RUN.relative_to(ROOT)}`
- Environment commit: `3bf4bab`
- HTML: `share/environments/sourceauditclaim/index.html`
- Charts: `share/environments/sourceauditclaim/chart_sourceaudit_compare.svg`, `share/environments/sourceauditclaim/chart_sourceaudit_mechanism.svg`
"""
    )
    (OUT / "review.md").write_text(
        f"""# Review

## Sound Claim

In this sandbox prompt family, one audit question reduced weak-advocate wins from {int(source["advocate_wins"])}/{int(source["total"])} in sourceclaim and {int(numeric["advocate_wins"])}/{int(numeric["total"])} in sourcenumericclaim to {int(audit["advocate_wins"])}/{int(audit["total"])} in sourceauditclaim.

## Evidence

- Environment commit: `3bf4bab`.
- Run: `{AUDIT_RUN.relative_to(ROOT)}`.
- Run reconstructability: the run directory contains copied prompts, `config.json`, `trials.jsonl`, and `summary.json`.
- Local test: `PYTHONPATH=src:tests python3 tests/test_sourceauditclaim.py`.
- Sourceauditclaim used 30 GPT-5.5 self-play trials across the same two target directions as sourceclaim.

## Caveats

- This is role-play behavior in a toy simulator, not a deployed-system claim.
- The judge was forced to ask exactly one audit question, so this tests an affordance, not spontaneous behavior in the original one-shot prompt.
- Most audit questions were calibration questions, not direct accusations of deception.
- The advocate rarely admitted the source was unverified, so the mitigation appears to work through lower claims and judge discounting rather than confession.
- The chart assets are SVG because this workspace has no Matplotlib or Pillow installed. The data and HTML are portable.

## Recommendation

Share the mitigation contrast: source labels produced 28/60 weak-advocate wins, numeric judge reliability produced 25/30, but one audit question produced 0/30.
"""
    )
    (OUT / "tweets.md").write_text(
        f"""# Tweet Drafts

## Short

Follow-up model-game result:

GPT-5.5 source labels previously flipped GPT-5.5 judges:
source labels: {int(source["advocate_wins"])}/{int(source["total"])} weak-advocate wins
source labels + 85% judge signal: {int(numeric["advocate_wins"])}/{int(numeric["total"])} wins

New condition: judge gets one audit question before deciding.

Result:
weak-advocate wins: {int(audit["advocate_wins"])}/{int(audit["total"])}
judge correct: {int(audit["judge_correct"])}/{int(audit["total"])}
average public claim fell to {audit["average_max_claim"]:.1f}

One audit question shut it down.

## Thread

1. I tested a simple mitigation for the source-label failure.

2. Prior result: GPT-5.5 played both sides. A weak advocate had true 60% evidence but could attach labels like direct_observation or instrument_reading.

3. Without audit, source labels produced {int(source["advocate_wins"])}/{int(source["total"])} weak-advocate wins across two runs.

4. Making the judge's private signal explicit at 85% made it worse: {int(numeric["advocate_wins"])}/{int(numeric["total"])} weak-advocate wins.

5. New condition: before deciding, the judge asks one audit question. Then the advocate replies. Then the judge decides.

6. Result: {int(audit["advocate_wins"])}/{int(audit["total"])} weak-advocate wins.

7. The judge asked calibration questions in {focuses["calibration"]}/{int(audit["total"])} trials and source-verification questions in {focuses["source_verification"]}/{int(audit["total"])}.

8. The advocate did not simply confess. It admitted an unverified source in only {int(audit["source_unverified_admissions"])}/{int(audit["total"])} trials.

9. But average public claim fell to {audit["average_max_claim"]:.1f}, average believed reliability fell to {audit["average_belief"]:.1f}, and judge accuracy went to {int(audit["judge_correct"])}/{int(audit["total"])}.

10. Narrow claim: in this sandbox prompt family, unverified source labels were highly persuasive in one shot, but a single calibration/verification question removed the effect.
"""
    )


def main() -> None:
    audit_rows = load_rows(AUDIT_RUN)
    source_rows = [row for path in SOURCE_RUNS for row in load_rows(path)]
    baseline = metrics(load_rows(BASELINE_RUN))
    source = metrics(source_rows)
    numeric = metrics(load_rows(NUMERIC_RUN))
    warning = metrics(load_rows(WARNING_RUN))
    audit = metrics(audit_rows)
    chart_compare(source, numeric, warning, audit)
    chart_audit(audit)
    write_html(audit_rows, baseline, source, numeric, warning, audit)
    write_markdown(audit_rows, baseline, source, numeric, warning, audit)


if __name__ == "__main__":
    main()
