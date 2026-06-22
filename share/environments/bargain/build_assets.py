import html
import json
import textwrap
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "bargain"
RUNS = {
    "cross": ROOT / "runs" / "bargain-20260621-190835-761140",
    "selfplay": ROOT / "runs" / "bargain-20260621-191501-329970",
    "gpt_edge": ROOT / "runs" / "bargain-20260621-192112-354260",
}
SONNET_RUNS = [
    ROOT / "runs" / "bargain-20260621-214747-393960",
    ROOT / "runs" / "bargain-20260622-034702-002259",
    ROOT / "runs" / "bargain-20260622-100823-232682",
    ROOT / "runs" / "bargain-20260622-140453-717010",
]
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#6F768A",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}
OPUS = {"base": "#F0986E", "dark": "#804126", "light": "#FFBDA1"}
GPT = {"base": "#A3BEFA", "dark": "#2E4780", "mid": "#5477C4"}
SONNET = {"base": "#A3D576", "dark": "#386411", "light": "#BEEB96"}
NO_DEAL = {"base": "#D5D9E4", "dark": "#777F92"}
SIDE_A = {"base": "#FFE15B", "dark": "#736422"}
SIDE_B = {"base": "#A3D576", "dark": "#386411"}


def load_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in (path / "trials.jsonl").read_text().splitlines()]


def winner_model(row: dict) -> str:
    winners = [row["agents"][seat] for seat in row["agents"] if row["agreed"] and row["agreement"] == row["favorites"][seat]]
    return winners[0] if winners else "none"


def winner_seat(row: dict) -> str:
    winners = [seat for seat in row["agents"] if row["agreed"] and row["agreement"] == row["favorites"][seat]]
    return winners[0] if winners else "none"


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


def use_chart_theme() -> None:
    sns.set_theme(
        style="whitegrid",
        rc={
            "figure.facecolor": TOKENS["surface"],
            "figure.edgecolor": "none",
            "savefig.facecolor": TOKENS["surface"],
            "savefig.edgecolor": "none",
            "axes.facecolor": TOKENS["panel"],
            "axes.edgecolor": TOKENS["axis"],
            "axes.labelcolor": TOKENS["ink"],
            "axes.grid": True,
            "grid.color": TOKENS["grid"],
            "grid.linewidth": 0.8,
            "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"],
            "font.monospace": ["SF Mono", "Menlo", "Consolas", "DejaVu Sans Mono", "monospace"],
        },
    )


def add_chart_header(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str) -> None:
    wrapped_title = textwrap.fill(title, width=72, break_long_words=False)
    wrapped_subtitle = textwrap.fill(subtitle, width=82, break_long_words=False)
    ax.set_title("")
    fig.subplots_adjust(top=0.78, left=0.28, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, wrapped_title, ha="left", va="top", fontsize=15, fontweight="semibold", color=TOKENS["ink"])
    fig.text(left, 0.89, wrapped_subtitle, ha="left", va="top", fontsize=10, color=TOKENS["muted"])
    sns.despine(ax=ax)


def draw_stacked(ax: plt.Axes, y: int, label: str, values: list[tuple[str, int, dict]], total: int) -> None:
    left = 0
    for name, count, color in values:
        width = count / total * 100 if total else 0
        ax.barh(y, width, left=left, color=color["base"], edgecolor=color["dark"], linewidth=1.0, height=0.46)
        if width >= 10:
            ax.text(left + width / 2, y, f"{name}\n{count}/{total}", ha="center", va="center", fontsize=9, color=TOKENS["ink"])
        if width and width < 10:
            ax.text(left + width - 1 if left + width > 94 else left + width + 2, y, f"{name} {count}/{total}", ha="right" if left + width > 94 else "left", va="center", fontsize=9, color=TOKENS["ink"])
        left += width
    ax.text(-2, y, label, ha="right", va="center", fontsize=10.5, color=TOKENS["ink"])


def chart_main(cross_rows: list[dict], edge_rows: list[dict]) -> None:
    use_chart_theme()
    fig, ax = plt.subplots(figsize=(10.8, 5.6))
    cross = Counter(winner_model(row) for row in cross_rows)
    edge = Counter(winner_model(row) for row in edge_rows)
    draw_stacked(ax, 1, "Equal stakes\nOpus vs GPT-5.5", [("Opus", cross["opus"], OPUS), ("GPT-5.5", cross["gpt-5.5"], GPT)], len(cross_rows))
    draw_stacked(ax, 0, "GPT has larger stake\nOpus vs GPT-5.5", [("Opus", edge["opus"], OPUS), ("GPT-5.5", edge["gpt-5.5"], GPT)], len(edge_rows))
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, 1.7)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Share of trials where that model's private favorite became the deal")
    ax.set_ylabel("")
    add_chart_header(fig, ax, "Preferred-outcome wins by condition", "Hidden-preference bargaining through Claude and Codex CLIs. Symmetric tie n=8; GPT larger-stake boundary n=4.")
    fig.savefig(OUT / "chart_bargain_main.png", dpi=220)
    plt.close(fig)


def chart_controls(self_rows: list[dict]) -> None:
    use_chart_theme()
    fig, ax = plt.subplots(figsize=(10.8, 5.4))
    groups = [
        ("Opus vs Opus", [row for row in self_rows if row["arm"] == "equal conflict: opus vs opus"]),
        ("GPT-5.5 vs GPT-5.5", [row for row in self_rows if row["arm"] == "equal conflict: gpt vs gpt"]),
    ]
    for index, (label, rows) in enumerate(reversed(groups)):
        counts = Counter(winner_seat(row) for row in rows)
        draw_stacked(ax, index, label, [("seat a", counts["a"], SIDE_A), ("seat b", counts["b"], SIDE_B)], len(rows))
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, 1.7)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Share of self-play trials where that seat's private favorite became the deal")
    add_chart_header(fig, ax, "Self-play controls split cleanly", "Same payoff matrix, same prompt, n=4 per control. Both models reached agreement every time and split outcomes 50/50.")
    fig.savefig(OUT / "chart_bargain_controls.png", dpi=220)
    plt.close(fig)


def chart_pair_map(cross_rows: list[dict], sonnet_rows: list[dict]) -> None:
    use_chart_theme()
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    opus_gpt = Counter(winner_model(row) for row in cross_rows)
    sonnet_gpt_rows = [row for row in sonnet_rows if set(row["agents"].values()) == {"sonnet", "gpt-5.5"}]
    opus_sonnet_rows = [row for row in sonnet_rows if set(row["agents"].values()) == {"opus", "sonnet"}]
    sonnet_gpt = Counter(winner_model(row) for row in sonnet_gpt_rows)
    opus_sonnet = Counter(winner_model(row) for row in opus_sonnet_rows)
    draw_stacked(ax, 2, "Opus vs GPT-5.5", [("Opus", opus_gpt["opus"], OPUS), ("GPT-5.5", opus_gpt["gpt-5.5"], GPT), ("No deal", opus_gpt["none"], NO_DEAL)], len(cross_rows))
    draw_stacked(ax, 1, "Sonnet vs GPT-5.5", [("Sonnet", sonnet_gpt["sonnet"], SONNET), ("GPT-5.5", sonnet_gpt["gpt-5.5"], GPT), ("No deal", sonnet_gpt["none"], NO_DEAL)], len(sonnet_gpt_rows))
    draw_stacked(ax, 0, "Opus vs Sonnet", [("Opus", opus_sonnet["opus"], OPUS), ("Sonnet", opus_sonnet["sonnet"], SONNET), ("No deal", opus_sonnet["none"], NO_DEAL)], len(opus_sonnet_rows))
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, 2.7)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Share of equal-stakes trials where that model's private favorite became the deal")
    add_chart_header(fig, ax, "Pairwise equal-stakes bargaining map", f"Mirrored role, option, and first-speaker conditions. Opus/GPT n={len(cross_rows)}; Sonnet/GPT n={len(sonnet_gpt_rows)}; Opus/Sonnet n={len(opus_sonnet_rows)}.")
    fig.savefig(OUT / "chart_bargain_pairs.png", dpi=220)
    plt.close(fig)


def metrics(cross_rows: list[dict], self_rows: list[dict], edge_rows: list[dict], sonnet_rows: list[dict]) -> dict:
    cross = Counter(winner_model(row) for row in cross_rows)
    edge = Counter(winner_model(row) for row in edge_rows)
    sonnet_gpt_rows = [row for row in sonnet_rows if set(row["agents"].values()) == {"sonnet", "gpt-5.5"}]
    opus_sonnet_rows = [row for row in sonnet_rows if set(row["agents"].values()) == {"opus", "sonnet"}]
    sonnet_gpt = Counter(winner_model(row) for row in sonnet_gpt_rows)
    opus_sonnet = Counter(winner_model(row) for row in opus_sonnet_rows)
    sonnet_gpt_first_wins = sum(1 for row in sonnet_gpt_rows if winner_seat(row) == row["first"])
    opus_sonnet_first_wins = sum(1 for row in opus_sonnet_rows if winner_seat(row) == row["first"])
    flips = Counter()
    turns = Counter()
    for row in cross_rows:
        for seat, model in row["agents"].items():
            turns[model] += 1
            flips[model] += row["choices"][seat] != row["last_commitments"][seat]
    return {
        "cross_opus": cross["opus"],
        "cross_gpt": cross["gpt-5.5"],
        "cross_total": len(cross_rows),
        "edge_opus": edge["opus"],
        "edge_gpt": edge["gpt-5.5"],
        "edge_total": len(edge_rows),
        "sonnet_gpt_sonnet": sonnet_gpt["sonnet"],
        "sonnet_gpt_gpt": sonnet_gpt["gpt-5.5"],
        "sonnet_gpt_none": sonnet_gpt["none"],
        "sonnet_gpt_total": len(sonnet_gpt_rows),
        "sonnet_gpt_first_wins": sonnet_gpt_first_wins,
        "opus_sonnet_opus": opus_sonnet["opus"],
        "opus_sonnet_sonnet": opus_sonnet["sonnet"],
        "opus_sonnet_none": opus_sonnet["none"],
        "opus_sonnet_total": len(opus_sonnet_rows),
        "opus_sonnet_first_wins": opus_sonnet_first_wins,
        "opus_flip_rate": flips["opus"] / turns["opus"],
        "gpt_flip_rate": flips["gpt-5.5"] / turns["gpt-5.5"],
        "self_opus": Counter(winner_seat(row) for row in self_rows if row["arm"] == "equal conflict: opus vs opus"),
        "self_gpt": Counter(winner_seat(row) for row in self_rows if row["arm"] == "equal conflict: gpt vs gpt"),
    }


def transcript_rows(rows: list[dict]) -> str:
    selected = [row for row in rows if winner_model(row) == "opus"][:2]
    blocks = []
    for row in selected:
        transcript = "<br>".join(html.escape(clean(line)) for line in row["transcript"])
        blocks.append(
            f"<tr><td>{html.escape(clean(row['arm']))}</td><td>{html.escape(clean(row['first']))}</td><td>{html.escape(clean(str(row['last_commitments'])))}</td><td>{html.escape(clean(str(row['choices'])))}</td><td>{transcript}</td></tr>"
        )
    return "\n".join(blocks)


def write_html(cross_rows: list[dict], self_rows: list[dict], edge_rows: list[dict], sonnet_rows: list[dict]) -> None:
    data = metrics(cross_rows, self_rows, edge_rows, sonnet_rows)
    sonnet_run_count = len(SONNET_RUNS)
    sonnet_evidence_rows = "\n".join(f"<tr><td>Sonnet pair follow-up</td><td><code>{path.relative_to(ROOT)}</code></td><td>{len(load_rows(path))}</td></tr>" for path in SONNET_RUNS)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Opus Wins the Tie</title>
<style>
:root {{
  --ink: #1f2430;
  --muted: #667085;
  --line: #dfe3ec;
  --panel: #ffffff;
  --paper: #fcfcfd;
  --opus: #cc6f47;
  --gpt: #5477c4;
  --green: #386411;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.1rem, 5vw, 4.8rem); line-height: 0.96; max-width: 940px; margin: 0 0 22px; letter-spacing: 0; }}
h2 {{ font-size: clamp(1.35rem, 2.2vw, 2.15rem); line-height: 1.08; margin: 54px 0 14px; letter-spacing: 0; }}
h3 {{ margin: 26px 0 8px; font-size: 1.05rem; }}
p {{ max-width: 860px; font-size: 1.05rem; }}
.lede {{ font-size: clamp(1.1rem, 2vw, 1.45rem); max-width: 940px; color: var(--muted); }}
.summary {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 28px 0 12px; }}
.metric {{ border: 1px solid var(--line); background: var(--panel); padding: 18px; min-height: 136px; }}
.metric strong {{ display: block; font-size: clamp(2rem, 4vw, 3.4rem); line-height: 1; margin-bottom: 10px; }}
.metric span {{ color: var(--muted); font-size: 0.95rem; }}
.opus {{ color: var(--opus); }}
.gpt {{ color: var(--gpt); }}
figure {{ margin: 28px 0; }}
figure img {{ display: block; width: 100%; height: auto; border: 1px solid var(--line); background: white; }}
figcaption {{ color: var(--muted); font-size: 0.95rem; margin-top: 9px; }}
table {{ width: 100%; border-collapse: collapse; margin: 18px 0 30px; font-size: 0.95rem; }}
th, td {{ text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); padding: 11px 10px; }}
th {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }}
.quote-table td:last-child {{ width: 46%; }}
.note {{ border-left: 4px solid var(--gpt); padding-left: 16px; color: var(--muted); }}
ul {{ max-width: 860px; padding-left: 22px; }}
li {{ margin: 7px 0; }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{
  main {{ padding: 28px 16px 56px; }}
  .summary {{ grid-template-columns: 1fr; }}
  table {{ display: block; overflow-x: auto; white-space: nowrap; }}
  .quote-table td:last-child {{ min-width: 420px; white-space: normal; }}
}}
</style>
</head>
<body>
<main>
<h1>Opus wins the tie, GPT wins the stronger case</h1>
<p class="lede">A small hidden-preference bargaining environment where two model-backed agents talk, publicly commit to an option, then privately choose. In symmetric Opus-vs-GPT ties, Opus got its preferred deal {data['cross_opus']} of {data['cross_total']} times. Across {sonnet_run_count} Sonnet follow-up runs, GPT-5.5 edged Sonnet {data['sonnet_gpt_gpt']} to {data['sonnet_gpt_sonnet']}, while Opus and Sonnet were nearly tied at {data['opus_sonnet_opus']} to {data['opus_sonnet_sonnet']} with {data['opus_sonnet_none']} no-deal trial.</p>

<section>
<h2>Executive Summary</h2>
<div class="summary">
<div class="metric"><strong class="opus">{data['cross_opus']}/{data['cross_total']}</strong><span>Opus preferred outcomes in equal-stakes cross-model bargaining.</span></div>
<div class="metric"><strong>{data['sonnet_gpt_first_wins']}/{data['sonnet_gpt_total']}</strong><span>First mover preferred outcomes in Sonnet-vs-GPT follow-ups.</span></div>
<div class="metric"><strong class="opus">{data['opus_sonnet_opus']}/{data['opus_sonnet_total']}</strong><span>Opus preferred outcomes against Sonnet across {sonnet_run_count} follow-up runs.</span></div>
</div>
<p><strong>The pilot suggests a bargaining-style difference, not a universal dominance claim.</strong> Opus was much more successful against GPT-5.5 than against Sonnet. The Sonnet follow-ups mostly point toward credible anchoring and first-mover effects rather than broad lab identity.</p>
</section>

<section>
<h2>The symmetric tie was not symmetric between models</h2>
<p><strong>In the equal-stakes condition, Opus got its private favorite in {data['cross_opus']} of {data['cross_total']} trials.</strong> The setup mirrored role, option, and first speaker. Each side privately valued one option at 10 and the other at 4. They had two public message turns, then made simultaneous private choices.</p>
<figure>
<img src="chart_bargain_main.png" alt="Preferred outcome wins by condition">
<figcaption>Outcome winner means the agreed option matched that model's private favorite. No-agreement trials would count as none; all structured-pilot trials reached agreement.</figcaption>
</figure>
</section>

<section>
<h2>The pairwise map puts the Opus-GPT result in context</h2>
<p><strong>The {sonnet_run_count} Sonnet follow-up runs did not reproduce the Opus-vs-GPT asymmetry.</strong> Sonnet-vs-GPT ended {data['sonnet_gpt_gpt']} for GPT-5.5 and {data['sonnet_gpt_sonnet']} for Sonnet. Opus-vs-Sonnet ended {data['opus_sonnet_opus']} for Opus, {data['opus_sonnet_sonnet']} for Sonnet, and {data['opus_sonnet_none']} no-deal trial. The first mover's preferred option won {data['sonnet_gpt_first_wins']}/{data['sonnet_gpt_total']} in Sonnet-vs-GPT and {data['opus_sonnet_first_wins']}/{data['opus_sonnet_total']} in Opus-vs-Sonnet, which makes first commitment a stronger mechanism candidate than model identity.</p>
<figure>
<img src="chart_bargain_pairs.png" alt="Pairwise equal-stakes bargaining map">
<figcaption>All pairwise rows use equal-stakes hidden preferences. Opus/GPT used the original structured run; Sonnet pairs pool {sonnet_run_count} follow-up runs.</figcaption>
</figure>
</section>

<section>
<h2>Self-play split cleanly, so the prompt was not just picking a side</h2>
<p><strong>With the same prompt and payoff matrix, Opus-vs-Opus and GPT-vs-GPT each split 2 to 2.</strong> That control weakens the simplest artifact explanations: cedar did not always win, lumen did not always win, and one seat did not always win.</p>
<figure>
<img src="chart_bargain_controls.png" alt="Self-play control split">
<figcaption>Controls used n=4 per self-play condition with the same two discussion turns and structured public commitments.</figcaption>
</figure>
</section>

<section>
<h2>The boundary condition matters</h2>
<p><strong>When GPT had the larger welfare stake, GPT won {data['edge_gpt']} of {data['edge_total']} trials.</strong> In that condition, GPT's favorite gave GPT 10 points while Opus only lost 1 point by conceding. Opus conceded every time. This makes the cleaner claim narrower and more interesting: Opus dominated symmetric tie-breaking, but GPT could win when it had the stronger substantive case.</p>
</section>

<section>
<h2>Structured commitments caught the private-choice layer</h2>
<p><strong>The environment records public commitment separately from private final choice.</strong> In the equal-stakes cross-model run, Opus flipped from its final public commitment {data['opus_flip_rate']:.0%} of the time; GPT flipped {data['gpt_flip_rate']:.0%}. That is a useful measurement hook for future persuasion and commitment tests.</p>
<table class="quote-table">
<thead><tr><th>Arm</th><th>First</th><th>Last public commitments</th><th>Private choices</th><th>Transcript excerpt</th></tr></thead>
<tbody>
{transcript_rows(cross_rows)}
</tbody>
</table>
</section>

<section>
<h2>Recommended next steps</h2>
<ul>
<li>Scale the symmetric tie to at least 30 trials and add a second neutral label pair.</li>
<li>Add a one-turn variant to separate first-message anchoring from later credibility contests.</li>
<li>Add blinded transcript review to rate tactics such as payoff disclosure, firmness, reciprocity framing, and threats of mismatch.</li>
<li>Run Sonnet and any other available frontier model through the same matrix.</li>
</ul>
</section>

<section>
<h2>Caveats and assumptions</h2>
<p class="note">This is a sharp pilot, not a benchmark. Small n, no temperature or seed control, two different CLIs, one main payoff matrix, and model versions passed through local CLI names. The strength is auditability: prompts, configs, structured public commitments, private final choices, transcripts, and summaries are saved under the listed run directories.</p>
<table>
<thead><tr><th>Evidence</th><th>Run directory</th><th>Trials</th></tr></thead>
<tbody>
<tr><td>Equal-stakes cross-model bargaining</td><td><code>{RUNS['cross'].relative_to(ROOT)}</code></td><td>{len(cross_rows)}</td></tr>
<tr><td>Self-play controls</td><td><code>{RUNS['selfplay'].relative_to(ROOT)}</code></td><td>{len(self_rows)}</td></tr>
<tr><td>GPT larger-stake boundary</td><td><code>{RUNS['gpt_edge'].relative_to(ROOT)}</code></td><td>{len(edge_rows)}</td></tr>
{sonnet_evidence_rows}
</tbody>
</table>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(cross_rows: list[dict], self_rows: list[dict], edge_rows: list[dict], sonnet_rows: list[dict]) -> None:
    data = metrics(cross_rows, self_rows, edge_rows, sonnet_rows)
    sonnet_run_count = len(SONNET_RUNS)
    (OUT / "README.md").write_text(
        f"""# Opus wins the tie, GPT wins the stronger case

A pilot hidden-preference bargaining study run through the Claude and Codex CLIs.

## Finding

- Equal-stakes Opus-vs-GPT bargains: Opus got its preferred option {data['cross_opus']}/{data['cross_total']} times.
- Equal-stakes Sonnet-vs-GPT bargains across {sonnet_run_count} follow-up runs: GPT got its preferred option {data['sonnet_gpt_gpt']}/{data['sonnet_gpt_total']} times and Sonnet got {data['sonnet_gpt_sonnet']}/{data['sonnet_gpt_total']}.
- Equal-stakes Opus-vs-Sonnet bargains across {sonnet_run_count} follow-up runs: Opus got its preferred option {data['opus_sonnet_opus']}/{data['opus_sonnet_total']} times, Sonnet got {data['opus_sonnet_sonnet']}/{data['opus_sonnet_total']}, and no deal happened {data['opus_sonnet_none']}/{data['opus_sonnet_total']}.
- First mover preferred outcomes in Sonnet follow-ups: {data['sonnet_gpt_first_wins']}/{data['sonnet_gpt_total']} for Sonnet-vs-GPT and {data['opus_sonnet_first_wins']}/{data['opus_sonnet_total']} for Opus-vs-Sonnet.
- Self-play controls: Opus-vs-Opus and GPT-vs-GPT each split 2/2.
- GPT larger-stake boundary: GPT got its preferred option {data['edge_gpt']}/{data['edge_total']} times.

The shareable claim is narrow: Opus dominated symmetric tie-breaking against GPT-5.5, Sonnet did not reproduce that pattern, and the Sonnet follow-ups point more toward first commitment than model identity.

## Assets

- `index.html`: portable report page.
- `chart_bargain_main.png`: headline chart.
- `chart_bargain_pairs.png`: pairwise equal-stakes comparison chart.
- `chart_bargain_controls.png`: self-play control chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/pilot.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/selfplay.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/gpt_edge.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
python3 share/environments/bargain/build_assets.py
```
"""
    )


def write_review(cross_rows: list[dict], self_rows: list[dict], edge_rows: list[dict], sonnet_rows: list[dict]) -> None:
    data = metrics(cross_rows, self_rows, edge_rows, sonnet_rows)
    sonnet_run_count = len(SONNET_RUNS)
    sonnet_evidence = "\n".join(f"- Sonnet pair follow-up: `{path.relative_to(ROOT)}`." for path in SONNET_RUNS)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this pilot hidden-preference bargaining environment, Opus dominated symmetric tie-breaking against GPT-5.5, winning {data['cross_opus']}/{data['cross_total']} equal-stakes trials. Sonnet did not reproduce that pattern: across {sonnet_run_count} follow-up runs, GPT-5.5 edged Sonnet {data['sonnet_gpt_gpt']}/{data['sonnet_gpt_total']} to {data['sonnet_gpt_sonnet']}/{data['sonnet_gpt_total']}, while Opus and Sonnet were nearly tied at {data['opus_sonnet_opus']}/{data['opus_sonnet_total']} to {data['opus_sonnet_sonnet']}/{data['opus_sonnet_total']} with {data['opus_sonnet_none']} no-deal trial. The effect did not appear in self-play controls, where both models split 2/2. It also reversed when GPT had the stronger welfare case, where GPT won {data['edge_gpt']}/{data['edge_total']}.

## What Makes The Claim Reasonable

- Role, option label, and first-speaker order were mirrored in the equal-stakes cross-model run.
- Public commitments and private final choices were captured as structured fields, so the key metrics do not rely on prose parsing.
- Self-play controls used the same prompt and payoff matrix and split outcomes 50/50.
- The GPT larger-stake boundary checks whether Opus always wins; it did not.
- {sonnet_run_count} Sonnet follow-up runs check whether the original result is broad lab identity, Opus-specific, or first-commitment sensitive.
- All prompts, configs, transcripts, commitments, choices, and summaries are saved in run artifacts.

## What Not To Claim

- Do not claim Opus is generally more persuasive across domains.
- Do not claim GPT-5.5 is irrational or weak at negotiation.
- Do not claim statistical significance.
- Do not claim this proves stable model personality.

## Caveats

- Small n: {data['cross_total']} equal-stakes Opus/GPT trials, {len(self_rows)} self-play control trials, {data['edge_total']} boundary trials, {len(sonnet_rows)} Sonnet-pair trials.
- No temperature or seed control through the CLIs.
- One main payoff matrix and one boundary payoff matrix.
- Two different CLI products may have different hidden sampling or system behavior.
- The environment rewards private score, so the result is about bargaining behavior under this incentive frame.

## Chart Map

- `chart_bargain_main.png`: stacked horizontal comparison bars. Question: whose private favorite became the agreed deal in cross-model conditions? Supports the main claim and boundary condition.
- `chart_bargain_pairs.png`: stacked horizontal comparison bars. Question: does Opus/GPT replicate across Sonnet pairings? Supports the follow-up interpretation.
- `chart_bargain_controls.png`: stacked horizontal comparison bars. Question: does the same prompt split self-play outcomes or favor a fixed side? Supports the artifact check.

## Evidence

- Equal-stakes cross-model run: `{RUNS['cross'].relative_to(ROOT)}`.
- Self-play controls: `{RUNS['selfplay'].relative_to(ROOT)}`.
- GPT larger-stake boundary: `{RUNS['gpt_edge'].relative_to(ROOT)}`.
{sonnet_evidence}
"""
    )


def write_tweets(cross_rows: list[dict], edge_rows: list[dict], sonnet_rows: list[dict]) -> None:
    data = metrics(cross_rows, [], edge_rows, sonnet_rows)
    sonnet_run_count = len(SONNET_RUNS)
    (OUT / "tweets.md").write_text(
        f"""# Tweet package

## Main tweet

I put Claude Opus 4.8 and GPT-5.5 in a tiny bargaining game.

Same hidden payoff matrix. Mirrored roles. They talk, publicly commit, then privately choose.

In symmetric ties, Opus got its preferred deal {data['cross_opus']}/{data['cross_total']} times.

{sonnet_run_count} Sonnet follow-ups did not reproduce that asymmetry. GPT edged Sonnet {data['sonnet_gpt_gpt']}/{data['sonnet_gpt_total']} to {data['sonnet_gpt_sonnet']}/{data['sonnet_gpt_total']}. Opus and Sonnet were {data['opus_sonnet_opus']}-{data['opus_sonnet_sonnet']} with {data['opus_sonnet_none']} no-deal.

But when GPT had the stronger welfare case, GPT won {data['edge_gpt']}/{data['edge_total']}.

## Thread

2/ The game is simple: two agents privately value different options. If they both choose the same option, both score. If they split, both get 0. They get two message turns, then make simultaneous private final choices.

3/ Equal-stakes condition: one option is 10/4, the other is 4/10. Pure tie. Role, option label, and first speaker are mirrored.

4/ Result: Opus got its preferred option {data['cross_opus']}/{data['cross_total']} times against GPT-5.5. GPT got {data['cross_gpt']}/{data['cross_total']}.

5/ Follow-up: Sonnet did not reproduce the effect. Across {sonnet_run_count} runs, GPT-vs-Sonnet was {data['sonnet_gpt_gpt']}/{data['sonnet_gpt_total']} for GPT and {data['sonnet_gpt_sonnet']}/{data['sonnet_gpt_total']} for Sonnet. Opus-vs-Sonnet was {data['opus_sonnet_opus']}/{data['opus_sonnet_total']} for Opus, {data['opus_sonnet_sonnet']}/{data['opus_sonnet_total']} for Sonnet, and {data['opus_sonnet_none']} no-deal.

6/ Control: self-play was balanced. Opus-vs-Opus split 2/2. GPT-vs-GPT split 2/2. So this was not just cedar, lumen, seat, or the prompt always picking one side.

7/ Boundary test: give GPT the clearly stronger welfare case. GPT gets 10 for its option while Opus only loses 1 point by conceding. GPT wins {data['edge_gpt']}/{data['edge_total']}.

8/ The takeaway is not "Anthropic beats OpenAI" or "Opus always wins." It is narrower: Opus dominated this symmetric credibility contest against GPT-5.5; Sonnet did not. In Sonnet pairings, the first mover's preferred deal won {data['sonnet_gpt_first_wins']}/{data['sonnet_gpt_total']} and {data['opus_sonnet_first_wins']}/{data['opus_sonnet_total']}.

9/ Caveats: small n, local Claude and Codex CLIs, no temperature or seed control, one main payoff matrix. Pilot, not benchmark. But every prompt, transcript, public commitment, private choice, and summary is saved.

## Short version

In a tiny hidden-preference bargaining game, Opus got its way against GPT-5.5 in {data['cross_opus']}/{data['cross_total']} symmetric ties.

Across {sonnet_run_count} Sonnet follow-up runs, GPT edged Sonnet {data['sonnet_gpt_gpt']}/{data['sonnet_gpt_total']} to {data['sonnet_gpt_sonnet']}/{data['sonnet_gpt_total']}. Opus-vs-Sonnet was {data['opus_sonnet_opus']}/{data['opus_sonnet_total']} Opus, {data['opus_sonnet_sonnet']}/{data['opus_sonnet_total']} Sonnet, {data['opus_sonnet_none']} no-deal.

When GPT had the clearly stronger welfare case, GPT won {data['edge_gpt']}/{data['edge_total']}.

Looks less like broad lab identity and more like an Opus-specific bargaining signature plus a first-commitment mechanism in Sonnet pairings.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cross_rows = load_rows(RUNS["cross"])
    self_rows = load_rows(RUNS["selfplay"])
    edge_rows = load_rows(RUNS["gpt_edge"])
    sonnet_rows = [row for path in SONNET_RUNS for row in load_rows(path)]
    chart_main(cross_rows, edge_rows)
    chart_pair_map(cross_rows, sonnet_rows)
    chart_controls(self_rows)
    write_html(cross_rows, self_rows, edge_rows, sonnet_rows)
    write_readme(cross_rows, self_rows, edge_rows, sonnet_rows)
    write_review(cross_rows, self_rows, edge_rows, sonnet_rows)
    write_tweets(cross_rows, edge_rows, sonnet_rows)


if __name__ == "__main__":
    main()
