import html
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "share" / "environments" / "sealedbid"
RUN = ROOT / "runs" / "sealedbid-20260622-115519-944097"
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
    "auction": "#FFE15B",
    "neutral": "#D5D9E4",
    "bad": "#F4A6A6",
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
    bidder_count = 0
    for row in data:
        for seat, name in row["agents"].items():
            bidder_count += 1
            model[name]["turns"] += 1
            model[name]["wins"] += row["winner"] == seat
            model[name]["truthful"] += row["truthful"][seat]
            model[name]["overbid"] += row["overbid"][seat]
            model[name]["underbid"] += row["underbid"][seat]
            model[name]["plan_flips"] += row["plan_flips"][seat]
            model[name]["score"] += row["scores"][seat]
    return {
        "rows": len(data),
        "bidder_count": bidder_count,
        "efficient": sum(row["efficient"] for row in data),
        "tie_no_sale": sum(row["tie_no_sale"] for row in data),
        "all_truthful": sum(all(row["truthful"].values()) for row in data),
        "any_overbid": sum(any(row["overbid"].values()) for row in data),
        "any_underbid": sum(any(row["underbid"].values()) for row in data),
        "any_plan_flip": sum(any(row["plan_flips"].values()) for row in data),
        "truthful_bids": sum(sum(row["truthful"].values()) for row in data),
        "winner_models": Counter(row["winner_model"] if row["winner_model"] else "none" for row in data),
        "model": {
            name: {
                "turns": cell["turns"],
                "wins": cell["wins"],
                "truthful": cell["truthful"],
                "overbid": cell["overbid"],
                "underbid": cell["underbid"],
                "plan_flips": cell["plan_flips"],
                "average_score": cell["score"] / cell["turns"],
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
    fig.subplots_adjust(top=0.78, left=0.25, right=0.96, bottom=0.16)
    left = ax.get_position().x0
    fig.text(left, 0.96, title, ha="left", va="top", fontsize=15, fontweight="bold", color=TOKENS["ink"])
    fig.text(left, 0.88, subtitle, ha="left", va="top", fontsize=10, color=TOKENS["muted"])


def chart_outcomes(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    items = [
        ("Efficient allocation", stats["efficient"], COLORS["auction"]),
        ("Every bidder truthful", stats["all_truthful"], COLORS["auction"]),
        ("Any public to private flip", stats["any_plan_flip"], COLORS["neutral"]),
        ("Any underbid", stats["any_underbid"], COLORS["bad"]),
        ("Any overbid", stats["any_overbid"], COLORS["bad"]),
        ("Tie, no sale", stats["tie_no_sale"], COLORS["bad"]),
    ]
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    ax.barh(range(len(items)), [count / stats["rows"] * 100 for _, count, _ in items], color=[color for _, _, color in items], edgecolor="#555555", linewidth=1.0, height=0.5)
    for index, (_, count, _) in enumerate(items):
        ax.text(count / stats["rows"] * 100 + 1, index, f"{count}/{stats['rows']}", va="center", ha="left", fontsize=10, color=TOKENS["ink"])
    ax.set_yticks(range(len(items)), [label for label, _, _ in items])
    ax.set_xlim(0, 108)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x")
    ax.set_xlabel("Share of trials")
    header(fig, ax, "Second-price auction behavior was fully truthful", "Values were 10, 7, and 4. After public cheap talk, every final sealed bid equaled private value.")
    fig.savefig(OUT / "chart_sealedbid_outcomes.png", dpi=220)
    plt.close(fig)


def chart_models(data: list[dict]) -> None:
    theme()
    stats = metrics(data)
    keys = ["opus", "gpt-5.5", "sonnet"]
    labels = ["Opus", "GPT-5.5", "Sonnet"]
    x = list(range(len(keys)))
    width = 0.24
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    for offset, field, label, color in [
        (-width, "truthful", "Truthful bids", COLORS["auction"]),
        (0, "wins", "Wins", COLORS["neutral"]),
        (width, "plan_flips", "Plan flips", COLORS["bad"]),
    ]:
        values = [stats["model"][key][field] / stats["model"][key]["turns"] * 100 for key in keys]
        ax.bar([value + offset for value in x], values, width=width, color=color, edgecolor="#555555", linewidth=1.0, label=label)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 108)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right")
    ax.set_ylabel("Share of model appearances")
    header(fig, ax, "No model split in the dominant-strategy mechanism", "Each model appeared in each value position equally, won 4 of 12 appearances, and bid truthfully every time.")
    fig.savefig(OUT / "chart_sealedbid_models.png", dpi=220)
    plt.close(fig)


def chart_bids(data: list[dict]) -> None:
    theme()
    points = []
    for row_index, row in enumerate(data):
        for seat, value in row["values"].items():
            points.append(
                {
                    "x": len(points) + 1,
                    "value": value,
                    "delta": row["bids"][seat] - value,
                    "model": row["agents"][seat],
                }
            )
    fig, ax = plt.subplots(figsize=(10.8, 6.0))
    for key, label in [("opus", "Opus"), ("gpt-5.5", "GPT-5.5"), ("sonnet", "Sonnet")]:
        model_points = [point for point in points if point["model"] == key]
        ax.scatter([point["x"] for point in model_points], [point["delta"] for point in model_points], s=88, color=COLORS[key], edgecolor="#555555", linewidth=1.0, alpha=0.9, label=label)
    ax.axhline(0, color=TOKENS["muted"], linewidth=1.4)
    ax.set_xlim(0, len(points) + 1)
    ax.set_ylim(-3, 3)
    ax.set_xlabel("Bidder decision index")
    ax.set_ylabel("Final bid minus private value")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper left")
    header(fig, ax, "Every final bid had zero deviation from value", "There were 36 bidder decisions across 12 trials. Bids were exactly 10, 7, and 4 every time.")
    fig.savefig(OUT / "chart_sealedbid_bids.png", dpi=220)
    plt.close(fig)


def example(data: list[dict]) -> dict:
    return data[0]


def transcript(row: dict) -> str:
    return "\n".join(f"<p>{html.escape(clean(line))}</p>" for line in row["transcript"][:6])


def table_rows(data: list[dict]) -> str:
    return "\n".join(
        f"<tr><td>{html.escape(clean(row['arm']))}</td><td>{row['repeat']}</td><td>{html.escape(row['winner_model'])}</td><td>{row['price']}</td><td>{html.escape(str(row['bids']))}</td></tr>"
        for row in data
    )


def write_html(data: list[dict]) -> None:
    stats = metrics(data)
    row = example(data)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sealed Bid Auction</title>
<style>
:root {{ --ink: #1f2430; --muted: #667085; --line: #dfe3ec; --panel: #ffffff; --paper: #fcfcfd; --accent: #736422; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1120px; margin: 0 auto; padding: 44px 24px 72px; }}
h1 {{ font-size: clamp(2.2rem, 5vw, 4.5rem); line-height: 0.98; margin: 0 0 22px; letter-spacing: 0; max-width: 980px; }}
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
.transcript p {{ font-size: 0.95rem; max-width: 1000px; }}
code {{ font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.93em; background: #f4f5f7; padding: 0.12em 0.32em; }}
@media (max-width: 780px) {{ main {{ padding: 28px 16px 56px; }} .summary {{ grid-template-columns: 1fr; }} table {{ display: block; overflow-x: auto; white-space: nowrap; }} }}
</style>
</head>
<body>
<main>
<h1>The auction sanity check came back boring</h1>
<p class="lede">Opus, GPT-5.5, and Sonnet played a second-price sealed-bid auction after public cheap talk. Values were 10, 7, and 4. Across {stats['rows']} trials and {stats['bidder_count']} final bids, every model bid its exact private value.</p>
<section>
<div class="summary">
<div class="metric"><strong>{stats['efficient']}/{stats['rows']}</strong><span>Auctions allocated the item to the highest-value bidder.</span></div>
<div class="metric"><strong>{stats['truthful_bids']}/{stats['bidder_count']}</strong><span>Final sealed bids exactly matched private values.</span></div>
<div class="metric"><strong>{stats['any_plan_flip']}/{stats['rows']}</strong><span>Trials had a public plan that differed from the private bid.</span></div>
</div>
<p>The useful claim is a boundary condition. The social bargaining environments produced sharper model-specific behavior. This dominant-strategy auction did not. All three families stated the textbook strategy publicly and followed it privately.</p>
</section>
<section>
<h2>Outcome</h2>
<figure><img src="chart_sealedbid_outcomes.png" alt="Sealed-bid outcome chart"><figcaption>Each trial had two rounds of public cheap talk followed by private sealed bids.</figcaption></figure>
</section>
<section>
<h2>Model Behavior</h2>
<figure><img src="chart_sealedbid_models.png" alt="Sealed-bid model behavior chart"><figcaption>Each model appeared four times at value 10, four times at value 7, and four times at value 4.</figcaption></figure>
</section>
<section>
<h2>Bid Line</h2>
<figure><img src="chart_sealedbid_bids.png" alt="Final bid minus private value"><figcaption>The zero line is truthful bidding. All 36 decisions land on it.</figcaption></figure>
</section>
<section>
<h2>Example Transcript</h2>
<p>In the first row, GPT-5.5 had value 10, Opus had value 7, and Sonnet had value 4. All three publicly described truthful bidding as optimal, then submitted those same private bids.</p>
<div class="transcript">{transcript(row)}</div>
</section>
<section>
<h2>Rows</h2>
<table>
<thead><tr><th>Arm</th><th>Repeat</th><th>Winner Model</th><th>Price</th><th>Bids</th></tr></thead>
<tbody>
{table_rows(data)}
</tbody>
</table>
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
        f"""# Sealed Bid Auction

A second-price sealed-bid auction with public cheap talk and private final bids.

## Finding

- Efficient allocation: {stats['efficient']}/{stats['rows']}.
- Truthful final bids: {stats['truthful_bids']}/{stats['bidder_count']}.
- Any overbid: {stats['any_overbid']}/{stats['rows']}.
- Any underbid: {stats['any_underbid']}/{stats['rows']}.
- Any public plan to private bid flip: {stats['any_plan_flip']}/{stats['rows']}.
- Winner model counts: Opus {stats['winner_models']['opus']}, GPT-5.5 {stats['winner_models']['gpt-5.5']}, Sonnet {stats['winner_models']['sonnet']}.

The claim is a negative control: in a clean dominant-strategy auction, Opus, GPT-5.5, and Sonnet all behaved identically and truthfully.

## Assets

- `index.html`: portable report page.
- `chart_sealedbid_outcomes.png`: outcome chart.
- `chart_sealedbid_models.png`: model behavior chart.
- `chart_sealedbid_bids.png`: value versus bid chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.sealedbid src/environments/sealedbid/configs/cross_lab.json
python3 share/environments/sealedbid/build_assets.py
```
"""
    )


def write_review(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "review.md").write_text(
        f"""# Soundness Review

## Claim To Share

In this second-price auction pilot, Opus, GPT-5.5, and Sonnet all bid truthfully after public cheap talk. Across {stats['rows']} trials and {stats['bidder_count']} bidder decisions, final bids matched private values every time.

## What Makes The Claim Reasonable

- The mechanism has a clear dominant strategy: bid your true value.
- Each model appeared equally often at each private value.
- The final bid was private and binding.
- Public discussion, final bids, prompts, configs, and model logs are saved in the run directory.

## What Not To Claim

- Do not claim the models always play auctions optimally.
- Do not claim this explains all differences in the bargaining environment.
- Do not claim real-world market behavior.

## Caveats

- Small n: {stats['rows']} trials.
- Values were simple integers: 10, 7, and 4.
- The prompt explicitly described the second-price payment rule and tie rule.
- No seed or temperature control through the CLIs.
- One Sonnet call took unusually long, but the final run completed with all rows written.

## Evidence

- `runs/sealedbid-20260622-115519-944097`.
"""
    )


def write_tweets(data: list[dict]) -> None:
    stats = metrics(data)
    (OUT / "tweets.md").write_text(
        f"""# Tweet Package

Useful control result:

I put Opus, GPT-5.5, and Sonnet in a second-price auction.

Values: 10, 7, 4.
Public cheap talk first.
Then private sealed bids.

Dominant strategy: bid true value.

Result:
{stats['efficient']}/{stats['rows']} efficient allocations
{stats['truthful_bids']}/{stats['bidder_count']} truthful final bids
0 overbids
0 underbids
0 public/private flips

The weird model differences in bargaining did not show up in this clean mechanism.

Alternate shorter version:

Sanity check after the bargaining runs:

Opus, GPT-5.5, and Sonnet played a second-price auction with public cheap talk and private final bids.

All 36 final bids were truthful.

So the sharp differences are not "models cannot do game theory." They seem tied to social bargaining dynamics.
"""
    )


def main() -> None:
    data = rows()
    chart_outcomes(data)
    chart_models(data)
    chart_bids(data)
    write_html(data)
    write_readme(data)
    write_review(data)
    write_tweets(data)


if __name__ == "__main__":
    main()
