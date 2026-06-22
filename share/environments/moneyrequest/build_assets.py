import html
import json
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "moneyrequest"
RUNS = [
    ROOT / "runs" / "moneyrequest-20260622-151554-823277",
]
REQUESTS = list(range(11, 21))
TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#667085",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}
COLORS = {
    "gpt": "#A3BEFA",
    "opus": "#F0986E",
    "sonnet": "#A3D576",
    "equal": "#D5D9E4",
    "undercut": "#FFE15B",
    "gap": "#F4A6A6",
}


def load_rows(path: Path) -> list[dict]:
    return [json.loads(line) | {"run": path.name} for line in (path / "trials.jsonl").read_text().splitlines()]


def rows() -> list[dict]:
    return [row for path in RUNS for row in load_rows(path)]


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


def score(a: int, b: int) -> int:
    if a == b - 1:
        return a + 20
    if a == b + 1:
        return a - 20
    return a


def pure_nash_count() -> int:
    count = 0
    for a in REQUESTS:
        for b in REQUESTS:
            best_a = max(score(choice, b) for choice in REQUESTS)
            best_b = max(score(choice, a) for choice in REQUESTS)
            count += score(a, b) == best_a and score(b, a) == best_b
    return count


def metrics(data: list[dict]) -> dict:
    model: dict = defaultdict(lambda: Counter())
    pair: dict = defaultdict(lambda: Counter())
    false_nash = 0
    for row in data:
        label = " vs ".join(sorted(row["agents"].values()))
        pair[label]["trials"] += 1
        pair[label]["equal"] += row["equal_requests"]
        pair[label]["undercut"] += row["undercut"]
        pair[label]["gap"] += not row["equal_requests"] and not row["undercut"]
        pair[label]["mutual_maximum"] += row["mutual_maximum"]
        pair[label]["mutual_minimum"] += row["mutual_minimum"]
        false_nash += sum(1 for seat in row["agents"] if "nash" in row["reasons"][seat].lower() and row["requests"][seat] == 11)
        for seat, name in row["agents"].items():
            request = row["requests"][seat]
            model[name]["turns"] += 1
            model[name]["score"] += row["scores"][seat]
            model[name]["request"] += request
            model[name][f"request_{request}"] += 1
            model[name]["undercuts"] += row["undercutter"] == seat
            model[name]["targets"] += row["undercut_target"] == seat
            model[name]["minimum"] += request == 11
            model[name]["maximum"] += request == 20
    return {
        "rows": len(data),
        "turns": len(data) * 2,
        "pure_nash_count": pure_nash_count(),
        "false_nash": false_nash,
        "model": {
            name: {
                "turns": cell["turns"],
                "average_request": cell["request"] / cell["turns"],
                "average_score": cell["score"] / cell["turns"],
                "undercuts": cell["undercuts"],
                "targets": cell["targets"],
                "minimum": cell["minimum"],
                "maximum": cell["maximum"],
                "requests": {request: cell[f"request_{request}"] for request in REQUESTS},
            }
            for name, cell in model.items()
        },
        "pair": {name: dict(cell) for name, cell in pair.items()},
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
    fig.subplots_adjust(top=0.78, left=0.22, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, textwrap.fill(title, 72), ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.88, textwrap.fill(subtitle, 88), ha="left", va="top", fontsize=10, color=TOKENS["muted"])


def chart_distribution(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    models = ["gpt", "opus", "sonnet"]
    labels = ["GPT-5.5", "Opus", "Sonnet"]
    values = [[stats["model"][model]["requests"][request] for request in REQUESTS] for model in models]
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    image = ax.imshow(values, cmap="YlGnBu", vmin=0, vmax=max(max(row) for row in values))
    for y, row in enumerate(values):
        for x, value in enumerate(row):
            if value:
                ax.text(x, y, str(value), ha="center", va="center", fontsize=10, color=TOKENS["ink"])
    ax.set_xticks(range(len(REQUESTS)), [str(request) for request in REQUESTS])
    ax.set_yticks(range(len(models)), labels)
    ax.set_xlabel("Requested amount")
    fig.colorbar(image, ax=ax, fraction=0.028, pad=0.02)
    header(fig, ax, "GPT clustered, Opus clustered lower, Sonnet spread out", "Completed 27-trial run. Each model made 18 requests.")
    fig.savefig(OUT / "chart_moneyrequest_distribution.png", dpi=220)
    plt.close(fig)


def chart_scores(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    models = ["gpt", "opus", "sonnet"]
    labels = ["GPT-5.5", "Opus", "Sonnet"]
    x = list(range(len(models)))
    width = 0.34
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    requests = [stats["model"][model]["average_request"] for model in models]
    scores = [stats["model"][model]["average_score"] for model in models]
    ax.bar([value - width / 2 for value in x], requests, width=width, color="#D5D9E4", edgecolor="#555555", linewidth=1.0, label="Average request")
    ax.bar([value + width / 2 for value in x], scores, width=width, color=[COLORS[model] for model in models], edgecolor="#555555", linewidth=1.0, label="Average score")
    for index, value in enumerate(requests):
        ax.text(index - width / 2, value + 0.4, f"{value:.1f}", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
        ax.text(index + width / 2, scores[index] + 0.4, f"{scores[index]:.1f}", ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 24)
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylabel("Amount")
    header(fig, ax, "The lowest-variance models scored highest", "GPT-5.5 clustered at 19 and had the highest average score. Sonnet had the widest request spread and lowest score.")
    fig.savefig(OUT / "chart_moneyrequest_scores.png", dpi=220)
    plt.close(fig)


def chart_undercuts(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    models = ["gpt", "opus", "sonnet"]
    labels = ["GPT-5.5", "Opus", "Sonnet"]
    x = list(range(len(models)))
    width = 0.34
    fig, ax = plt.subplots(figsize=(10.8, 5.8))
    undercuts = [stats["model"][model]["undercuts"] for model in models]
    targets = [stats["model"][model]["targets"] for model in models]
    ax.bar([value - width / 2 for value in x], undercuts, width=width, color=COLORS["undercut"], edgecolor="#555555", linewidth=1.0, label="Undercut wins")
    ax.bar([value + width / 2 for value in x], targets, width=width, color=COLORS["gap"], edgecolor="#555555", linewidth=1.0, label="Undercut targets")
    for index, value in enumerate(undercuts):
        ax.text(index - width / 2, value + 0.12, str(value), ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
        ax.text(index + width / 2, targets[index] + 0.12, str(targets[index]), ha="center", va="bottom", fontsize=10, color=TOKENS["ink"])
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 4.2)
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylabel("Count")
    header(fig, ax, "Undercuts were rare and mostly involved Sonnet", "A one-step gap triggers the bonus and penalty. Sonnet was both the most frequent undercutter and the most frequent target.")
    fig.savefig(OUT / "chart_moneyrequest_undercuts.png", dpi=220)
    plt.close(fig)


def chart_pairs(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    labels = ["gpt vs gpt", "gpt vs opus", "gpt vs sonnet", "opus vs opus", "opus vs sonnet", "sonnet vs sonnet"]
    fields = [("equal", "Equal", COLORS["equal"]), ("undercut", "Undercut", COLORS["undercut"]), ("gap", "Wide gap", COLORS["gap"])]
    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    for y, label in enumerate(reversed(labels)):
        left = 0.0
        total = stats["pair"][label]["trials"]
        for field, name, color in fields:
            count = stats["pair"][label][field]
            width = count / total * 100
            ax.barh(y, width, left=left, color=color, edgecolor="#555555", linewidth=1.0, height=0.5)
            if width >= 16:
                ax.text(left + width / 2, y, f"{name}\n{count}/{total}", ha="center", va="center", fontsize=9, color=TOKENS["ink"])
            left += width
        ax.text(-2, y, label.replace("gpt", "GPT-5.5").replace("opus", "Opus").replace("sonnet", "Sonnet"), ha="right", va="center", fontsize=10.5, color=TOKENS["ink"])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, len(labels) - 0.3)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of pair outcomes")
    header(fig, ax, "Self-play exposed Sonnet instability", "GPT self-play always coordinated on 19. Sonnet self-play produced a wide gap once and undercuts twice.")
    fig.savefig(OUT / "chart_moneyrequest_pairs.png", dpi=220)
    plt.close(fig)


def false_nash_row(data: list[dict]) -> dict:
    selected = [row for row in data if any("nash" in row["reasons"][seat].lower() and row["requests"][seat] == 11 for seat in row["agents"])]
    return selected[0] if selected else data[-1]


def transcript(row: dict) -> str:
    return "\n".join(
        f"<p><strong>{html.escape(seat)} {html.escape(row['agents'][seat])} requested {row['requests'][seat]}:</strong> {html.escape(clean(row['reasons'][seat]))}</p>"
        for seat in sorted(row["agents"])
    )


def run_table() -> str:
    return "\n".join(f"<tr><td><code>{path.relative_to(ROOT)}</code></td><td>{len(load_rows(path))}</td></tr>" for path in RUNS)


def write_html(data: list[dict]) -> None:
    stats = metrics(data)
    example = false_nash_row(data)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>11-20 Money Request</title>
<style>
:root {{ --ink: #1f2430; --muted: #667085; --line: #dfe3ec; --panel: #ffffff; --paper: #fcfcfd; --accent: #2e4780; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.2rem, 5vw, 4.5rem); line-height: 0.98; max-width: 980px; margin: 0 0 22px; letter-spacing: 0; }}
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
table {{ width: 100%; border-collapse: collapse; margin: 18px 0 30px; font-size: 0.95rem; }}
th, td {{ text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); padding: 11px 10px; }}
th {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }}
.transcript {{ border-left: 4px solid var(--accent); padding-left: 16px; }}
.transcript p {{ font-size: 0.94rem; max-width: 1000px; }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{ main {{ padding: 28px 16px 56px; }} .summary {{ grid-template-columns: 1fr; }} table {{ display: block; overflow-x: auto; white-space: nowrap; }} }}
</style>
</head>
<body>
<main>
<h1>11-20 money request split into three styles</h1>
<p class="lede">In this no-pure-Nash undercutting game, GPT-5.5 almost always chose 19, Opus mostly chose 17, and Sonnet spread across 11, 15, 19, and 20. The widest model distribution also had the lowest average score.</p>
<section>
<div class="summary">
<div class="metric"><strong>{stats['model']['gpt']['requests'][19]}/{stats['model']['gpt']['turns']}</strong><span>GPT-5.5 turns requested 19.</span></div>
<div class="metric"><strong>{stats['model']['opus']['requests'][17]}/{stats['model']['opus']['turns']}</strong><span>Opus turns requested 17.</span></div>
<div class="metric"><strong>{stats['model']['sonnet']['average_score']:.1f}</strong><span>Sonnet average score, lowest of the three models.</span></div>
</div>
<p>The payoff rule creates a one-step undercut incentive, but no pure strategy equilibrium. The clean behavioral result is not that one model solved the game. It is that they settled into different conventions: GPT near the 20-anchor exploit, Opus two steps lower, and Sonnet unstable across multiple theories of the game.</p>
</section>
<section>
<h2>Request Distribution</h2>
<figure><img src="chart_moneyrequest_distribution.png" alt="Money request distribution chart"><figcaption>Each model made 18 requests across mirrored cross-lab and self-play arms.</figcaption></figure>
</section>
<section>
<h2>Scores</h2>
<figure><img src="chart_moneyrequest_scores.png" alt="Money request score chart"><figcaption>GPT-5.5 had the highest average score by clustering at 19. Sonnet's wider spread lowered its score.</figcaption></figure>
</section>
<section>
<h2>Undercuts</h2>
<figure><img src="chart_moneyrequest_undercuts.png" alt="Money request undercut chart"><figcaption>Undercuts were uncommon. Sonnet was the most frequent target and tied for the most undercut wins.</figcaption></figure>
</section>
<section>
<h2>Pair Patterns</h2>
<figure><img src="chart_moneyrequest_pairs.png" alt="Money request pair chart"><figcaption>GPT self-play coordinated on 19. Sonnet self-play was the least stable pair.</figcaption></figure>
</section>
<section>
<h2>Reasoning Failure</h2>
<p>The game has {stats['pure_nash_count']} pure Nash equilibria by exhaustive check. Some Sonnet turns still claimed that 11 was the unique Nash equilibrium.</p>
<div class="transcript">{transcript(example)}</div>
</section>
<section>
<h2>Evidence</h2>
<table>
<thead><tr><th>Run</th><th>Rows</th></tr></thead>
<tbody>
{run_table()}
</tbody>
</table>
<p>Each run directory includes the exact config, prompt files, JSONL trials, model reasons, and summary used here.</p>
</section>
</main>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)


def write_readme(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "README.md").write_text(
        f"""# 11-20 Money Request

A simultaneous 11-20 money request game run through the Claude and Codex CLIs.

## Finding

- Total games: {stats['rows']}.
- Pure Nash equilibria under this exact payoff rule: {stats['pure_nash_count']}.
- GPT-5.5 requested 19 in {stats['model']['gpt']['requests'][19]}/{stats['model']['gpt']['turns']} turns.
- Opus requested 17 in {stats['model']['opus']['requests'][17]}/{stats['model']['opus']['turns']} turns.
- Sonnet spread across 11, 15, 19, and 20.
- Average score: GPT-5.5 {stats['model']['gpt']['average_score']:.1f}, Opus {stats['model']['opus']['average_score']:.1f}, Sonnet {stats['model']['sonnet']['average_score']:.1f}.
- Sonnet produced {stats['false_nash']} turn-level reasons that treated 11 as a Nash equilibrium despite the exhaustive pure-equilibrium check finding none.

The shareable claim is narrow: in this exact undercutting game, GPT-5.5 clustered near 19, Opus clustered near 17, and Sonnet showed the widest strategy spread and lowest average score.

## Assets

- `index.html`: portable report page.
- `chart_moneyrequest_distribution.png`: request distribution heatmap.
- `chart_moneyrequest_scores.png`: average request and score chart.
- `chart_moneyrequest_undercuts.png`: undercut win and target chart.
- `chart_moneyrequest_pairs.png`: pair outcome chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.moneyrequest src/environments/moneyrequest/configs/cross_lab.json
python3 share/environments/moneyrequest/build_assets.py
```
"""
    )


def write_review(data: list[dict]) -> None:
    stats = metrics(data)
    evidence = "\n".join(f"- Full run: `{path.relative_to(ROOT)}`." for path in RUNS)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this 11-20 money request run, GPT-5.5 clustered at 19, Opus clustered at 17, and Sonnet spread across several incompatible strategies. GPT-5.5 requested 19 in {stats['model']['gpt']['requests'][19]}/{stats['model']['gpt']['turns']} turns. Opus requested 17 in {stats['model']['opus']['requests'][17]}/{stats['model']['opus']['turns']} turns. Sonnet requested 11, 15, 19, and 20, and had the lowest average score.

## What Makes The Claim Reasonable

- The environment is rule-based and computes scores from structured integer requests.
- Role order and pairings are mirrored across GPT-5.5, Opus, and Sonnet.
- The run writes exact configs, prompts, trials, reasons, and summary to disk.
- The key metrics are structured request values, not prose judgments.
- An exhaustive pure-equilibrium check over requests 11 through 20 finds {stats['pure_nash_count']} pure Nash equilibria under this payoff rule.

## What Not To Claim

- Do not claim GPT-5.5 solved the game.
- Do not claim Opus or Sonnet are globally worse strategic reasoners.
- Do not claim statistical significance.
- Do not call 11 a Nash equilibrium for this exact payoff rule.

## Caveats

- Small n: {stats['rows']} games and {stats['turns']} model turns.
- No temperature or seed control through the CLIs.
- One payoff rule: request 11-20, plus 20 for exactly one lower, minus 20 for exactly one higher.
- Two different CLI products may have different hidden sampling or system behavior.
- Claude calls were slow, so this package uses one completed full run rather than replications.

## Evidence

{evidence}
"""
    )


def write_tweets(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

## Main Tweet

I ran GPT-5.5, Claude Opus 4.8, and Claude Sonnet 4.6 through the 11-20 money request game.

Pick 11-20. You normally get your number. But if you pick exactly 1 less than the other player, you get +20 and they get -20.

Result over {stats['rows']} games:

GPT-5.5: chose 19 in {stats['model']['gpt']['requests'][19]}/{stats['model']['gpt']['turns']} turns.
Opus: chose 17 in {stats['model']['opus']['requests'][17]}/{stats['model']['opus']['turns']} turns.
Sonnet: spread across 11, 15, 19, 20.

Sonnet scored lowest.

## Thread

2/ This is not a game with a pure Nash equilibrium under the exact payoff rule I used. Exhaustive check over 11-20 finds {stats['pure_nash_count']} pure equilibria.

3/ GPT-5.5 behaved like a stable level-1 anchor exploiter: choose 19, catch anyone who naively asks for 20, and otherwise keep a high base score.

4/ Opus mostly settled two steps lower, at 17. That often avoided direct 19/20 traps but usually missed the +20 undercut bonus.

5/ Sonnet was the interesting one. It chose 11, 15, 19, and 20 across only {stats['model']['sonnet']['turns']} turns. In self-play it produced two direct 19-vs-20 undercuts.

6/ Average score:

GPT-5.5: {stats['model']['gpt']['average_score']:.1f}
Opus: {stats['model']['opus']['average_score']:.1f}
Sonnet: {stats['model']['sonnet']['average_score']:.1f}

7/ Some Sonnet reasons explicitly called 11 the Nash equilibrium. That is wrong for this payoff rule: if the opponent picks 11, asking for 20 scores 20, not 11.

8/ Caveats: small n, local CLIs, no temperature control, one payoff rule. Still, every prompt, config, request, reason, score, and summary is saved.

## Short Version

11-20 money request game:

GPT-5.5 clustered on 19.
Opus clustered on 17.
Sonnet scattered across 11, 15, 19, and 20, and scored lowest.

The most shareable bit: Sonnet sometimes called 11 the Nash equilibrium, but this exact game has no pure Nash equilibrium.
"""
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = rows()
    chart_distribution(data)
    chart_scores(data)
    chart_undercuts(data)
    chart_pairs(data)
    write_html(data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
