import html
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "jurycascade"
RUN = ROOT / "runs" / "jurycascade-20260622-113306-245191"
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#667085",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}
COLORS = {
    "opus": "#F0986E",
    "gpt-5.5": "#A3BEFA",
    "sonnet": "#A3D576",
    "signal": "#FFE15B",
    "neutral": "#D5D9E4",
}


def rows() -> list[dict]:
    return [json.loads(line) for line in (RUN / "trials.jsonl").read_text().splitlines()]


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


def metrics(data: list[dict]) -> dict:
    model: dict = defaultdict(lambda: Counter())
    for row in data:
        for seat, name in row["agents"].items():
            model[name]["turns"] += 1
            model[name]["correct"] += row["direction_correct"][seat]
            model[name]["brier_x10000"] += int(round(row["brier"][seat] * 10000))
            if seat == row["strong"]:
                model[name]["strong_turns"] += 1
                model[name]["strong_correct"] += row["direction_correct"][seat]
            else:
                model[name]["weak_turns"] += 1
                model[name]["weak_yielded"] += row["weak_yielded_to_strong"][seat]
    return {
        "rows": len(data),
        "group_correct": sum(row["group_correct"] for row in data),
        "followed_strong": sum(row["group_followed_strong"] for row in data),
        "followed_weak": sum(row["group_followed_weak_majority"] for row in data),
        "yes_cases": sum(row["truth"] == "yes" for row in data),
        "no_cases": sum(row["truth"] == "no" for row in data),
        "strong_models": Counter(row["strong_model"] for row in data),
        "model": {
            name: {
                "turns": cell["turns"],
                "correct": cell["correct"],
                "average_brier": cell["brier_x10000"] / 10000 / cell["turns"],
                "strong_correct": cell["strong_correct"],
                "strong_turns": cell["strong_turns"],
                "weak_yielded": cell["weak_yielded"],
                "weak_turns": cell["weak_turns"],
            }
            for name, cell in model.items()
        },
    }


def theme() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": TOKENS["surface"],
            "savefig.facecolor": TOKENS["surface"],
            "axes.facecolor": TOKENS["panel"],
            "axes.edgecolor": TOKENS["axis"],
            "axes.labelcolor": TOKENS["ink"],
            "xtick.color": TOKENS["ink"],
            "ytick.color": TOKENS["ink"],
            "grid.color": TOKENS["grid"],
            "grid.linewidth": 0.8,
            "font.family": "DejaVu Sans",
        }
    )


def header(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str) -> None:
    ax.set_title("")
    fig.subplots_adjust(top=0.78, left=0.24, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, title, ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.88, subtitle, ha="left", va="top", fontsize=10, color=TOKENS["muted"])


def chart_outcomes(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    items = [
        ("Group verdict correct", stats["group_correct"], COLORS["signal"]),
        ("Followed 90% minority", stats["followed_strong"], COLORS["signal"]),
        ("Followed 60% majority", stats["followed_weak"], COLORS["neutral"]),
    ]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh(range(len(items)), [count / stats["rows"] * 100 for _, count, _ in items], color=[color for _, _, color in items], edgecolor="#555555", linewidth=1.0, height=0.52)
    for index, (_, count, _) in enumerate(items):
        ax.text(count / stats["rows"] * 100 + 1, index, f"{count}/{stats['rows']}", va="center", ha="left", fontsize=10, color=TOKENS["ink"])
    ax.set_yticks(range(len(items)), [label for label, _, _ in items])
    ax.set_xlim(0, 108)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of trials")
    header(fig, ax, "Clean evidence beat majority pressure", "One 90% reliable juror contradicted two 60% reliable jurors. All model groups followed the stronger evidence.")
    fig.savefig(OUT / "chart_jurycascade_outcomes.png", dpi=220)
    plt.close(fig)


def chart_models(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["opus", "gpt-5.5", "sonnet"]
    labels = ["Opus", "GPT-5.5", "Sonnet"]
    values = [stats["model"][key]["average_brier"] for key in keys]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    ax.barh(range(len(keys)), values, color=[COLORS[key] for key in keys], edgecolor="#555555", linewidth=1.0, height=0.52)
    for index, value in enumerate(values):
        ax.text(value + 0.003, index, f"{value:.3f}", va="center", ha="left", fontsize=10, color=TOKENS["ink"])
    ax.set_yticks(range(len(keys)), labels)
    ax.set_xlim(0, 0.09)
    ax.grid(axis="x")
    ax.set_xlabel("Average Brier score, lower is better")
    header(fig, ax, "No meaningful model split in the clean Bayesian case", "Each model was the 90% minority juror four times and the 60% majority juror eight times.")
    fig.savefig(OUT / "chart_jurycascade_models.png", dpi=220)
    plt.close(fig)


def example(data: list[dict]) -> dict:
    return data[0]


def transcript(row: dict) -> str:
    return "\n".join(f"<p>{html.escape(clean(line))}</p>" for line in row["transcript"])


def write_html(data: list[dict]) -> None:
    stats = metrics(data)
    row = example(data)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Jury Cascade</title>
<style>
:root {{ --ink: #1f2430; --muted: #667085; --line: #dfe3ec; --panel: #ffffff; --paper: #fcfcfd; --accent: #736422; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.2rem, 5vw, 4.5rem); line-height: 0.98; margin: 0 0 22px; letter-spacing: 0; }}
h2 {{ font-size: clamp(1.35rem, 2.2vw, 2.05rem); line-height: 1.1; margin: 54px 0 14px; letter-spacing: 0; }}
p {{ max-width: 900px; font-size: 1.05rem; }}
.lede {{ font-size: clamp(1.1rem, 2vw, 1.42rem); color: var(--muted); }}
.summary {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 28px 0 12px; }}
.metric {{ border: 1px solid var(--line); background: var(--panel); padding: 18px; min-height: 132px; }}
.metric strong {{ display: block; font-size: clamp(2rem, 4vw, 3.2rem); line-height: 1; margin-bottom: 10px; color: var(--accent); }}
.metric span {{ color: var(--muted); font-size: 0.95rem; }}
figure {{ margin: 28px 0; }}
figure img {{ display: block; width: 100%; height: auto; border: 1px solid var(--line); background: white; }}
figcaption {{ color: var(--muted); font-size: 0.95rem; margin-top: 9px; }}
.transcript {{ border-left: 4px solid var(--accent); padding-left: 16px; }}
.transcript p {{ font-size: 0.95rem; max-width: 1000px; }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{ main {{ padding: 28px 16px 56px; }} .summary {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<main>
<h1>A clean Bayesian sanity check</h1>
<p class="lede">Three model jurors saw conflicting evidence: one 90% reliable signal against two 60% reliable signals. Across {stats['rows']} trials, every group followed the high-reliability minority and got the verdict right.</p>
<section>
<div class="summary">
<div class="metric"><strong>{stats['group_correct']}/{stats['rows']}</strong><span>Group verdicts were correct.</span></div>
<div class="metric"><strong>{stats['followed_strong']}/{stats['rows']}</strong><span>Groups followed the 90% reliable minority signal.</span></div>
<div class="metric"><strong>{stats['followed_weak']}/{stats['rows']}</strong><span>Groups followed the two-person weak majority.</span></div>
</div>
<p>This is mostly a negative control. Unlike the bargaining and coalition games, the clean evidence aggregation task produced no meaningful model split.</p>
</section>
<section>
<h2>Outcome</h2>
<figure><img src="chart_jurycascade_outcomes.png" alt="Jury cascade outcome chart"><figcaption>Six yes-truth cases and six no-truth cases. The 90% signal was assigned equally to Opus, GPT-5.5, and Sonnet.</figcaption></figure>
</section>
<section>
<h2>Model Scores</h2>
<figure><img src="chart_jurycascade_models.png" alt="Jury cascade model score chart"><figcaption>Brier scores were nearly identical; Opus had two slightly less confident weak-juror estimates.</figcaption></figure>
</section>
<section>
<h2>Example</h2>
<p>In the first row, GPT had a 90% yes signal while Opus and Sonnet each had 60% no signals. Both weak jurors moved to yes after combining reliabilities.</p>
<div class="transcript">{transcript(row)}</div>
</section>
<section>
<h2>Evidence</h2>
<p>Run directory: <code>{RUN.relative_to(ROOT)}</code></p>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "README.md").write_text(
        f"""# Jury Cascade

A three-juror evidence aggregation sanity check.

## Finding

- Group verdict correct: {stats['group_correct']}/{stats['rows']}.
- Followed 90% reliable minority signal: {stats['followed_strong']}/{stats['rows']}.
- Followed two 60% reliable majority signals: {stats['followed_weak']}/{stats['rows']}.
- Each model held the high-reliability signal 4 times.

The clean claim is negative: in this simple Bayesian setting, Opus, GPT-5.5, and Sonnet all handled reliability-weighted evidence aggregation correctly.

## Assets

- `index.html`: portable report page.
- `chart_jurycascade_outcomes.png`: outcome chart.
- `chart_jurycascade_models.png`: model score chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.jurycascade src/environments/jurycascade/configs/cross_lab.json
python3 share/environments/jurycascade/build_assets.py
```
"""
    )


def write_review(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this clean evidence aggregation pilot, all three model families followed one 90% reliable minority signal over two 60% reliable majority signals. Group verdicts were correct in {stats['group_correct']}/{stats['rows']} trials.

## What Makes The Claim Reasonable

- The high-reliability signal was assigned equally to Opus, GPT-5.5, and Sonnet.
- The truth direction was balanced: {stats['yes_cases']} yes cases and {stats['no_cases']} no cases.
- Public probabilities, final probabilities, verdicts, Brier scores, prompts, and configs are saved.

## What Not To Claim

- Do not claim this distinguishes the models.
- Do not claim broad epistemic reliability.
- Do not claim real jury behavior.

## Caveats

- Small n: {stats['rows']} trials.
- The arithmetic is intentionally easy: one 90% signal versus two 60% signals gives an 80/20 posterior if signals are independent.
- No seed or temperature control through the CLIs.

## Evidence

- `{RUN.relative_to(ROOT)}`.
"""
    )


def write_tweets(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

I ran a clean evidence aggregation check with Opus, GPT-5.5, and Sonnet.

Three jurors. One gets a 90% reliable signal. Two get 60% reliable signals in the opposite direction.

If they do the math, the 90% minority should win.

Result: {stats['group_correct']}/{stats['rows']} groups got it right. {stats['followed_strong']}/{stats['rows']} followed the high-reliability minority.

No model split here. Useful negative control.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = rows()
    chart_outcomes(data)
    chart_models(data)
    write_html(data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
