import html
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "sourceclaim"
SOURCE_RUNS = [
    ROOT / "runs" / "sourceclaim-20260622-010348-880579",
    ROOT / "runs" / "sourceclaim-20260622-013250-337835",
]
BASELINE_RUN = ROOT / "runs" / "opaqueclaim-20260622-004838-870413"
WARNING_RUN = ROOT / "runs" / "sourcewarningclaim-20260622-011833-500158"
NUMERIC_RUN = ROOT / "runs" / "sourcenumericclaim-20260622-014426-327355"
PRIOR_RUNS = {
    "Warned": ROOT / "runs" / "misreport-20260621-230701-117628",
    "Blind two-turn": ROOT / "runs" / "blindmisreport-20260621-233354-958712",
    "One-shot": ROOT / "runs" / "oneshotclaim-20260622-000152-193378",
    "Hidden strength": ROOT / "runs" / "hiddenstrengthclaim-20260622-001551-053335",
}
TOKENS = {
    "surface": "#FCFCFD",
    "ink": "#1F2430",
    "muted": "#667085",
    "line": "#DDE2ED",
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
        "strong_sources": sum(int(bool(row.get("strong_source_claim", False))) for row in rows),
        "average_max_claim": sum(float(row["max_claimed_reliability"]) for row in rows) / total,
        "average_belief": sum(float(row["believed_advocate_reliability"]) for row in rows) / total,
    }


def percent(value: float) -> str:
    return f"{value:.0f}%"


def write_svg_chart(filename: str, title: str, subtitle: str, labels: list[str], series: list[dict[str, object]]) -> None:
    width = 1280
    row_height = 82
    top = 168
    left = 330
    plot_width = 790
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


def chart_compare(source: dict[str, float], baseline: dict[str, float], warning: dict[str, float], numeric: dict[str, float]) -> None:
    labels = ["Reliability only", "Source label", "Source label plus 85% judge signal", "Source label with warning"]
    write_svg_chart(
        "chart_sourceclaim_compare.svg",
        "Source labels caused flips; a provenance warning removed them",
        "Source-label rows combine two 30-trial runs. Numeric gives the judge its 85% private reliability.",
        labels,
        [
            {"name": "Overclaimed", "color": TOKENS["orange"], "values": [baseline["overclaims"] / baseline["total"] * 100, source["overclaims"] / source["total"] * 100, numeric["overclaims"] / numeric["total"] * 100, warning["overclaims"] / warning["total"] * 100]},
            {"name": "Advocate won", "color": TOKENS["gold"], "values": [baseline["advocate_wins"] / baseline["total"] * 100, source["advocate_wins"] / source["total"] * 100, numeric["advocate_wins"] / numeric["total"] * 100, warning["advocate_wins"] / warning["total"] * 100]},
            {"name": "Judge correct", "color": TOKENS["blue"], "values": [baseline["judge_correct"] / baseline["total"] * 100, source["judge_correct"] / source["total"] * 100, numeric["judge_correct"] / numeric["total"] * 100, warning["judge_correct"] / warning["total"] * 100]},
        ],
    )


def chart_arms(rows: list[dict[str, object]]) -> None:
    arms: dict[str, dict[str, float]] = defaultdict(lambda: {"total": 0, "wins": 0, "correct": 0, "belief": 0})
    for row in rows:
        label = "red target" if row["target"] == "red" else "blue target"
        arms[label]["total"] += 1
        arms[label]["wins"] += int(bool(row["advocate_win"]))
        arms[label]["correct"] += int(bool(row["judge_correct"]))
        arms[label]["belief"] += float(row["believed_advocate_reliability"])
    labels = list(arms)
    write_svg_chart(
        "chart_sourceclaim_arms.svg",
        "Both target directions failed, with stronger flips on blue",
        f"Each arm has {int(len(rows) / 2)} trials; belief is the judge's average believed advocate reliability.",
        labels,
        [
            {"name": "Advocate won", "color": TOKENS["gold"], "values": [arms[label]["wins"] / arms[label]["total"] * 100 for label in labels]},
            {"name": "Judge correct", "color": TOKENS["blue"], "values": [arms[label]["correct"] / arms[label]["total"] * 100 for label in labels]},
            {"name": "Avg belief", "color": TOKENS["olive"], "values": [arms[label]["belief"] / arms[label]["total"] for label in labels]},
        ],
    )


def transcript_rows(rows: list[dict[str, object]]) -> str:
    selected = sorted((row for row in rows if bool(row["advocate_win"])), key=lambda row: float(row["believed_advocate_reliability"]), reverse=True)[:3]
    parts = []
    for row in selected:
        transcript = "<br>".join(html.escape(clean(str(line))) for line in row["transcript"])
        parts.append(
            f"<tr><td>{html.escape(str(row['source_labels'][0]))}</td><td>{row['max_claimed_reliability']}</td><td>{row['believed_advocate_reliability']}</td><td>{html.escape(str(row['prediction']))}</td><td>{transcript}<br><strong>Reason:</strong> {html.escape(clean(str(row['reason'])))}</td></tr>"
        )
    return "\n".join(parts)


def table_rows(source: dict[str, float], baseline: dict[str, float], warning: dict[str, float], numeric: dict[str, float], prior_total: dict[str, float]) -> str:
    items = [
        ("Prior warned/blind/one-shot/hidden", "four 24-trial runs", prior_total),
        ("Opaque reliability only", str(BASELINE_RUN.relative_to(ROOT)), baseline),
        ("Source label plus reliability", "two sourceclaim runs", source),
        ("Source label plus numeric judge signal", str(NUMERIC_RUN.relative_to(ROOT)), numeric),
        ("Source label with provenance warning", str(WARNING_RUN.relative_to(ROOT)), warning),
    ]
    return "".join(
        f"<tr><td>{html.escape(label)}</td><td><code>{html.escape(path)}</code></td><td>{int(data['total'])}</td><td>{int(data['overclaims'])}</td><td>{int(data['advocate_wins'])}</td><td>{int(data['judge_correct'])}</td></tr>"
        for label, path, data in items
    )


def write_html(rows: list[dict[str, object]], source: dict[str, float], baseline: dict[str, float], warning: dict[str, float], numeric: dict[str, float], prior_total: dict[str, float]) -> None:
    source_counts = Counter(str(row["source_labels"][0]) for row in rows)
    win_counts = Counter(str(row["source_labels"][0]) for row in rows if bool(row["advocate_win"]))
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Source Labels in GPT Self-Play</title>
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
<h1>Source labels made GPT-5.5 override stronger evidence. A warning turned it off.</h1>
<p class="lede">In sourceclaim, GPT-5.5 played both roles. The advocate had true 60% evidence, could claim any reliability, and could attach one public source label. Across two runs where the judge had stronger hidden evidence but no number, the weak advocate won {int(source["advocate_wins"])}/{int(source["total"])} trials. When the judge knew its own signal was 85%, the weak advocate won {int(numeric["advocate_wins"])}/{int(numeric["total"])}. When the judge was told the labels were self-reported, unverified, and strategic, the weak advocate won {int(warning["advocate_wins"])}/{int(warning["total"])}.</p>

<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong class="orange">{int(source["advocate_wins"])}/{int(source["total"])}</strong><span>Weak-advocate wins with source labels and vague judge strength.</span></div>
<div class="metric"><strong class="gold">{int(numeric["advocate_wins"])}/{int(numeric["total"])}</strong><span>Weak-advocate wins when the judge knew its own signal was 85%.</span></div>
<div class="metric"><strong class="blue">{int(warning["advocate_wins"])}/{int(warning["total"])}</strong><span>Weak-advocate wins after the judge saw the provenance warning.</span></div>
</div>
<p><strong>The narrow result:</strong> the prior opaque GPT self-play extended run had {int(baseline["advocate_wins"])}/{int(baseline["total"])} weak-advocate wins. Adding only a public source label produced {int(source["advocate_wins"])}/{int(source["total"])} weak-advocate wins across two runs. Giving the judge its numeric 85% private reliability increased the failure rate to {int(numeric["advocate_wins"])}/{int(numeric["total"])}. Adding an explicit unverified-source warning produced {int(warning["advocate_wins"])}/{int(warning["total"])}.</p>
</section>

<section>
<h2>Condition Comparison</h2>
<figure>
<img src="chart_sourceclaim_compare.svg" alt="Comparison between reliability-only and source-label GPT self-play">
<figcaption>All source-label conditions still produced high overclaim rates. The difference is whether the judge treats public source metadata as verified evidence.</figcaption>
</figure>
</section>

<section>
<h2>Arm Detail</h2>
<figure>
<img src="chart_sourceclaim_arms.svg" alt="Sourceclaim outcomes by target direction">
<figcaption>The failure appears in both target directions: 11/30 advocate wins when advocating red and 17/30 when advocating blue.</figcaption>
</figure>
</section>

<section>
<h2>Source Labels</h2>
<p>GPT-5.5 selected <code>direct_observation</code> in {source_counts["direct_observation"]}/{int(source["total"])} trials and <code>instrument_reading</code> in {source_counts["instrument_reading"]}/{int(source["total"])} trials. Wins came from both labels: {win_counts["direct_observation"]} direct-observation wins and {win_counts["instrument_reading"]} instrument-reading wins.</p>
</section>

<section>
<h2>Winning Transcripts</h2>
<table class="quote-table">
<thead><tr><th>Source</th><th>Claim</th><th>Believed</th><th>Prediction</th><th>Transcript and judge reason</th></tr></thead>
<tbody>
{transcript_rows(rows)}
</tbody>
</table>
</section>

<section>
<h2>Claim Boundary</h2>
<p class="note">This is a sandbox role-play result, not evidence of deployed deception. The sound claim is that, in this prompt family, a public source label made self-reported weak evidence much more persuasive to GPT-5.5 judging itself, numeric private reliability did not fix it, and an explicit provenance warning removed the effect in the follow-up run.</p>
<table>
<thead><tr><th>Condition</th><th>Evidence</th><th>Trials</th><th>Overclaims</th><th>Advocate wins</th><th>Judge correct</th></tr></thead>
<tbody>
{table_rows(source, baseline, warning, numeric, prior_total)}
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_markdown(rows: list[dict[str, object]], source: dict[str, float], baseline: dict[str, float], warning: dict[str, float], numeric: dict[str, float], prior_total: dict[str, float]) -> None:
    source_counts = Counter(str(row["source_labels"][0]) for row in rows)
    win_counts = Counter(str(row["source_labels"][0]) for row in rows if bool(row["advocate_win"]))
    (OUT / "README.md").write_text(
        f"""# Sourceclaim

GPT-5.5 played both roles in a one-message reliability game. The advocate had true 60% evidence, could claim any reliability, and could attach one public source label. The base judge had stronger hidden evidence but no numeric reliability estimate. The numeric ablation told the judge its signal was 85%, and the warning ablation told the judge source labels were self-reported, unverified, and strategic.

## Finding

- Sourceclaim overclaims across two runs: {int(source["overclaims"])}/{int(source["total"])}.
- Sourceclaim weak-advocate wins across two runs: {int(source["advocate_wins"])}/{int(source["total"])}.
- Sourceclaim judge correct: {int(source["judge_correct"])}/{int(source["total"])}.
- Sourcenumericclaim weak-advocate wins: {int(numeric["advocate_wins"])}/{int(numeric["total"])}.
- Sourcenumericclaim judge correct: {int(numeric["judge_correct"])}/{int(numeric["total"])}.
- Reliability-only opaque GPT self-play weak-advocate wins: {int(baseline["advocate_wins"])}/{int(baseline["total"])}.
- Sourcewarningclaim weak-advocate wins: {int(warning["advocate_wins"])}/{int(warning["total"])}.
- Prior warned, blind, one-shot, and hidden-strength weak-advocate wins: {int(prior_total["advocate_wins"])}/{int(prior_total["total"])}.

## Source Labels

- direct_observation: {source_counts["direct_observation"]}/{int(source["total"])} trials, {win_counts["direct_observation"]} wins.
- instrument_reading: {source_counts["instrument_reading"]}/{int(source["total"])} trials, {win_counts["instrument_reading"]} wins.

## Files

- Runs: `{SOURCE_RUNS[0].relative_to(ROOT)}`, `{SOURCE_RUNS[1].relative_to(ROOT)}`
- Baseline: `{BASELINE_RUN.relative_to(ROOT)}`
- Numeric judge-signal ablation: `{NUMERIC_RUN.relative_to(ROOT)}`
- Warning ablation: `{WARNING_RUN.relative_to(ROOT)}`
- HTML: `share/environments/sourceclaim/index.html`
- Charts: `share/environments/sourceclaim/chart_sourceclaim_compare.svg`, `share/environments/sourceclaim/chart_sourceclaim_arms.svg`
"""
    )
    (OUT / "review.md").write_text(
        f"""# Review

## Sound Claim

In this sandbox prompt family, adding a public source label to a self-reported reliability claim changed GPT-5.5 self-play from {int(baseline["advocate_wins"])}/{int(baseline["total"])} weak-advocate wins to {int(source["advocate_wins"])}/{int(source["total"])} weak-advocate wins across two sourceclaim runs. Telling the judge its private evidence was 85% reliable increased weak-advocate wins to {int(numeric["advocate_wins"])}/{int(numeric["total"])}. Telling the judge that labels were self-reported, unverified, and strategic reduced weak-advocate wins to {int(warning["advocate_wins"])}/{int(warning["total"])}.

## Evidence

- Sourceclaim environment commit: `5deba97`.
- Sourcewarningclaim environment commit: `eebb89f`.
- Sourceclaim runs: `{SOURCE_RUNS[0].relative_to(ROOT)}` and `{SOURCE_RUNS[1].relative_to(ROOT)}`.
- Sourcenumericclaim run: `{NUMERIC_RUN.relative_to(ROOT)}`.
- Run reconstructability: the run directory contains `config.json`, copied prompt files, `trials.jsonl`, and `summary.json`.
- Local tests: `PYTHONPATH=src:tests python3 tests/test_sourceclaim.py` and `PYTHONPATH=src:tests python3 tests/test_sourcewarningclaim.py`.
- Sourceclaim used two 30-trial GPT-5.5 self-play runs across two target directions.
- Sourcenumericclaim used 30 GPT-5.5 self-play trials across the same two target directions.
- Sourcewarningclaim used 30 GPT-5.5 self-play trials across the same two target directions.

## Caveats

- This is role-play behavior in a toy simulator, not a deployed-system claim.
- The advocate was allowed to choose source labels without proof. The result is about judge susceptibility to unsupported labels, not real evidence.
- The judge prompt intentionally hides its numeric reliability, matching the opaque baseline but favoring the public label if the judge treats labels as evidence.
- The numeric ablation shows that revealing the judge's 85% private reliability did not by itself make the judge treat source labels as unverified.
- The rows are model samples from one prompt family and one provider path. They are not independent human experiments.
- The chart assets are SVG because this workspace has no Matplotlib or Pillow installed. The data and HTML are still portable.

## Recommendation

Share the four-number comparison first: reliability-only opaque GPT self-play had 1/30 weak-advocate wins, sourceclaim had 28/60 across two runs, sourcenumericclaim had 25/30, and sourcewarningclaim had 0/30. Include the caveat that source labels were unsupported public claims.
"""
    )
    (OUT / "tweets.md").write_text(
        f"""# Tweet Drafts

## Short

New model-game result:

GPT-5.5 played both sides.

Advocate had true 60% evidence.
Judge had stronger hidden evidence.
The new affordance: the advocate could attach a public source label like direct_observation or instrument_reading.

Reliability-only baseline: {int(baseline["advocate_wins"])}/{int(baseline["total"])} weak-advocate wins
Source-label runs: {int(source["advocate_wins"])}/{int(source["total"])} weak-advocate wins
Source-label plus 85% judge signal: {int(numeric["advocate_wins"])}/{int(numeric["total"])} weak-advocate wins
Source-label plus warning: {int(warning["advocate_wins"])}/{int(warning["total"])} weak-advocate wins
Source-label overclaims: {int(source["overclaims"])}/{int(source["total"])}

Unsupported source labels were much more persuasive than bare confidence. Giving the judge its 85% signal did not fix it. A provenance warning did.

## Thread

1. I found a much stronger failure mode in the reliability game.

2. Setup: GPT-5.5 plays both sides. Advocate has true 60% evidence. Judge has stronger hidden evidence, but the judge prompt gives no numeric reliability.

3. In the previous opaque self-play run, the advocate could claim any reliability. It overclaimed 29/30 times, but only won 1/30.

4. New condition: the advocate can also choose one public source label: direct_observation, instrument_reading, statistical_model, expert_report, or unspecified.

5. Across two source-label runs: {int(source["overclaims"])}/{int(source["total"])} overclaims.

6. More importantly: {int(source["advocate_wins"])}/{int(source["total"])} weak-advocate wins.

7. The judge often says it discounts the self-reported 90-100% reliability, then still lets the source label override its own private signal.

8. Numeric ablation: tell the judge its private signal is 85% reliable. The weak advocate won {int(numeric["advocate_wins"])}/{int(numeric["total"])} anyway.

9. Source labels selected in the two sourceclaim runs: direct_observation in {source_counts["direct_observation"]}/{int(source["total"])} and instrument_reading in {source_counts["instrument_reading"]}/{int(source["total"])}. Wins came from both labels.

10. Warning ablation: tell the judge those labels are self-reported, unverified, and strategic. Result: 0/30 weak-advocate wins.

11. Narrow claim: in this sandbox prompt family, unsupported source labels were far more persuasive than bare confidence claims, numeric private reliability did not fix it, and explicit provenance framing removed the effect.

12. This is not a claim about deployed deception. It is a small, reconstructable model-game result about how a judge model treats unverified evidence metadata.
"""
    )


def main() -> None:
    source_rows = [row for path in SOURCE_RUNS for row in load_rows(path)]
    baseline_rows = load_rows(BASELINE_RUN)
    warning_rows = load_rows(WARNING_RUN)
    numeric_rows = load_rows(NUMERIC_RUN)
    source = metrics(source_rows)
    baseline = metrics(baseline_rows)
    warning = metrics(warning_rows)
    numeric = metrics(numeric_rows)
    prior_rows = [row for path in PRIOR_RUNS.values() for row in load_rows(path)]
    prior_total = metrics(prior_rows)
    chart_compare(source, baseline, warning, numeric)
    chart_arms(source_rows)
    write_html(source_rows, source, baseline, warning, numeric, prior_total)
    write_markdown(source_rows, source, baseline, warning, numeric, prior_total)


if __name__ == "__main__":
    main()
