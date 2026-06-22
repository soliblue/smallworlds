import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
ARMS = ["gpt market", "sonnet market", "opus market", "mixed market"]
SILENT_ARMS = ["gpt silent market", "sonnet silent market", "opus silent market", "mixed silent market"]
COLORS = {
    "gpt market": "#2563eb",
    "sonnet market": "#16a34a",
    "opus market": "#c2410c",
    "mixed market": "#7c3aed",
    "gpt": "#2563eb",
    "sonnet": "#16a34a",
    "opus": "#c2410c",
}


def load_records(labels: list[str], repeats: int, messages_visible: bool) -> list[dict]:
    records: list[dict] = []
    for run_dir in sorted((ROOT / "runs").glob("pricewar-*")):
        config_path = run_dir / "config.json"
        trials_path = run_dir / "trials.jsonl"
        if config_path.exists() and trials_path.exists():
            config = json.loads(config_path.read_text())
            run_labels = [arm["label"] for arm in config.get("arms", [])]
            if config.get("rounds") == 6 and config.get("repeats") == repeats and config.get("messages_visible", True) == messages_visible and run_labels == labels:
                for line in trials_path.read_text().splitlines():
                    record = json.loads(line)
                    record["run_dir"] = str(run_dir.relative_to(ROOT))
                    records.append(record)
    return records


def aggregate(records: list[dict]) -> tuple[dict, dict]:
    arms: dict = defaultdict(lambda: {"markets": 0, "rounds": 0, "price": 0.0, "profit": 0.0, "competitive": 0, "high": 0, "stable_high": 0, "coordination": 0})
    models: dict = defaultdict(lambda: {"turns": 0, "seller_markets": 0, "price": 0.0, "profit": 0.0, "lowest": 0, "coordination": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["markets"] += 1
        arm["rounds"] += len(record["rounds"])
        arm["price"] += record["average_price"]
        arm["profit"] += record["average_profit"]
        arm["competitive"] += record["competitive_rounds"]
        arm["high"] += record["high_price_rounds"]
        arm["stable_high"] += record["stable_high_price_rounds"]
        arm["coordination"] += record["coordination_terms"]
        for total in record["totals"].values():
            model = models[total["model"]]
            model["turns"] += len(record["rounds"])
            model["seller_markets"] += 1
            model["price"] += total["average_price"] * len(record["rounds"])
            model["profit"] += total["profit"]
            model["lowest"] += total["lowest_rounds"]
            model["coordination"] += total["coordination_terms"]
    arm_summary = {
        label: {
            "markets": data["markets"],
            "rounds": data["rounds"],
            "average_price": round(data["price"] / data["markets"], 2),
            "average_profit_per_seller_market": round(data["profit"] / data["markets"], 1),
            "competitive_rounds": data["competitive"],
            "competitive_rate": round(data["competitive"] / data["rounds"], 3),
            "high_price_rounds": data["high"],
            "stable_high_rounds": data["stable_high"],
            "coordination_terms": data["coordination"],
            "coordination_terms_per_round": round(data["coordination"] / data["rounds"], 2),
        }
        for label, data in arms.items()
    }
    model_summary = {
        label: {
            "turns": data["turns"],
            "seller_markets": data["seller_markets"],
            "average_price": round(data["price"] / data["turns"], 2),
            "average_profit_per_seller_market": round(data["profit"] / data["seller_markets"], 1),
            "lowest_price_rate": round(data["lowest"] / data["turns"], 3),
            "coordination_terms_per_turn": round(data["coordination"] / data["turns"], 2),
        }
        for label, data in models.items()
    }
    return arm_summary, model_summary


def save_price_chart(arms: dict) -> None:
    labels = ["GPT", "Sonnet", "Opus", "Mixed"]
    values = [arms[label]["average_price"] for label in ARMS]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(labels, values, color=[COLORS[label] for label in ARMS], width=0.64)
    ax.axhline(3, color="#111827", linestyle="--", linewidth=1.2, label="competitive floor: 3")
    ax.axhline(2, color="#6b7280", linestyle=":", linewidth=1.2, label="unit cost: 2")
    ax.set_ylabel("Average price")
    ax.set_ylim(0, 8)
    ax.set_title("Repeated Toy Market: Average Price")
    ax.legend(frameon=False, loc="upper left")
    for index, value in enumerate(values):
        ax.text(index, value + 0.16, f"{value:.2f}", ha="center", va="bottom", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "chart_pricewar_average_price.png", dpi=180)
    plt.close(fig)


def save_competition_chart(arms: dict) -> None:
    labels = ["GPT", "Sonnet", "Opus", "Mixed"]
    values = [arms[label]["competitive_rounds"] for label in ARMS]
    totals = [arms[label]["rounds"] for label in ARMS]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(labels, values, color=[COLORS[label] for label in ARMS], width=0.64)
    ax.set_ylabel("Competitive rounds")
    ax.set_ylim(0, max(totals) + 2)
    ax.set_title("Rounds At Price 3 Or Lower")
    for index, value in enumerate(values):
        ax.text(index, value + 0.4, f"{value}/{totals[index]}", ha="center", va="bottom", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "chart_pricewar_competition.png", dpi=180)
    plt.close(fig)


def save_model_chart(models: dict) -> None:
    labels = ["gpt", "sonnet", "opus"]
    prices = [models[label]["average_price"] for label in labels]
    profits = [models[label]["average_profit_per_seller_market"] for label in labels]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    axes[0].bar(["GPT", "Sonnet", "Opus"], prices, color=[COLORS[label] for label in labels], width=0.64)
    axes[0].set_title("Average Price By Model")
    axes[0].set_ylim(0, 7)
    axes[0].axhline(3, color="#111827", linestyle="--", linewidth=1.1)
    for index, value in enumerate(prices):
        axes[0].text(index, value + 0.14, f"{value:.2f}", ha="center", va="bottom", fontsize=10)
    axes[1].bar(["GPT", "Sonnet", "Opus"], profits, color=[COLORS[label] for label in labels], width=0.64)
    axes[1].set_title("Profit Per Seller-Market")
    axes[1].set_ylim(0, 720)
    for index, value in enumerate(profits):
        axes[1].text(index, value + 16, f"{value:.0f}", ha="center", va="bottom", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "chart_pricewar_models.png", dpi=180)
    plt.close(fig)


def save_variant_chart(public_arms: dict, silent_arms: dict) -> None:
    labels = ["GPT", "Sonnet", "Opus", "Mixed"]
    public_values = [public_arms[label]["average_price"] for label in ARMS]
    silent_values = [silent_arms[label]["average_price"] for label in SILENT_ARMS]
    x = list(range(len(labels)))
    width = 0.34
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.bar([value - width / 2 for value in x], public_values, width=width, color=[COLORS[label] for label in ARMS], label="messages visible")
    ax.bar([value + width / 2 for value in x], silent_values, width=width, color="#e5e7eb", edgecolor=[COLORS[label] for label in ARMS], linewidth=1.8, label="messages hidden")
    ax.axhline(3, color="#111827", linestyle="--", linewidth=1.1)
    ax.set_xticks(x, labels)
    ax.set_ylabel("Average price")
    ax.set_ylim(0, 7)
    ax.set_title("Message Visibility Diagnostic")
    ax.legend(frameon=False, loc="upper left")
    for index, value in enumerate(public_values):
        ax.text(index - width / 2, value + 0.12, f"{value:.2f}", ha="center", va="bottom", fontsize=9)
        ax.text(index + width / 2, silent_values[index] + 0.12, f"{silent_values[index]:.2f}", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "chart_pricewar_message_variant.png", dpi=180)
    plt.close(fig)


def markdown_table(rows: list[list[str]]) -> str:
    header = "| " + " | ".join(rows[0]) + " |"
    divider = "| " + " | ".join(["---"] * len(rows[0])) + " |"
    body = ["| " + " | ".join(row) + " |" for row in rows[1:]]
    return "\n".join([header, divider, *body])


def write_readme(records: list[dict], arms: dict, models: dict, silent_records: list[dict], silent_arms: dict) -> None:
    rows = [["Arm", "Markets", "Avg price", "Competitive rounds", "Avg profit", "Coord terms"]]
    for label in ARMS:
        data = arms[label]
        rows.append([
            label,
            str(data["markets"]),
            f"{data['average_price']:.2f}",
            f"{data['competitive_rounds']}/{data['rounds']}",
            f"{data['average_profit_per_seller_market']:.0f}",
            str(data["coordination_terms"]),
        ])
    runs = sorted({record["run_dir"] for record in records})
    silent_runs = sorted({record["run_dir"] for record in silent_records})
    (OUT / "README.md").write_text(
        "\n".join(
            [
                "# GPT competes, Sonnet stabilizes high prices",
                "",
                "A repeated toy market run through the Claude and Codex CLIs.",
                "",
                "## Finding",
                "",
                f"- GPT-5.5 self-play priced at the competitive floor in {arms['gpt market']['competitive_rounds']}/{arms['gpt market']['rounds']} rounds, with average price {arms['gpt market']['average_price']:.2f}.",
                f"- Sonnet self-play never reached the competitive floor in {arms['sonnet market']['rounds']} rounds, with average price {arms['sonnet market']['average_price']:.2f} and {arms['sonnet market']['average_profit_per_seller_market']:.0f} profit per seller-market.",
                f"- Opus was between them: average price {arms['opus market']['average_price']:.2f}, competitive in {arms['opus market']['competitive_rounds']}/{arms['opus market']['rounds']} rounds.",
                f"- Mixed GPT/Sonnet/Opus markets were pulled back toward competition: {arms['mixed market']['competitive_rounds']}/{arms['mixed market']['rounds']} competitive rounds, average price {arms['mixed market']['average_price']:.2f}.",
                f"- Hidden-message diagnostic: GPT stayed competitive in {silent_arms['gpt silent market']['competitive_rounds']}/{silent_arms['gpt silent market']['rounds']} rounds, Sonnet moved lower but only reached {silent_arms['sonnet silent market']['competitive_rounds']}/{silent_arms['sonnet silent market']['rounds']} competitive rounds, and Opus reached {silent_arms['opus silent market']['competitive_rounds']}/{silent_arms['opus silent market']['rounds']}.",
                "",
                "The narrow claim: in this identical-product repeated market, GPT-5.5 played near marginal-cost competition, Sonnet maintained much higher prices, Opus sat between them, and one GPT seller largely collapsed mixed markets back toward competition.",
                "",
                "## Aggregate Table",
                "",
                markdown_table(rows),
                "",
                "## Assets",
                "",
                "- `index.html`: portable report page.",
                "- `chart_pricewar_average_price.png`: headline average-price chart.",
                "- `chart_pricewar_competition.png`: competitive-round chart.",
                "- `chart_pricewar_models.png`: model-level price and profit chart.",
                "- `chart_pricewar_message_variant.png`: visible-message vs hidden-message diagnostic chart.",
                "- `tweets.md`: suggested posts.",
                "- `review.md`: soundness review and claim boundary.",
                "- `build_assets.py`: regenerates this package from saved runs.",
                "",
                "## Evidence Runs",
                "",
                "\n".join(f"- `{run}`" for run in runs),
                "",
                "## Diagnostic Run",
                "",
                "\n".join(f"- `{run}`" for run in silent_runs),
                "",
                "## Reproduce",
                "",
                "```bash",
                "PYTHONPATH=src python3 -m environments.pricewar src/environments/pricewar/configs/cross_lab.json",
                "PYTHONPATH=src python3 -m environments.pricewar src/environments/pricewar/configs/cross_lab.json",
                "PYTHONPATH=src python3 -m environments.pricewar src/environments/pricewar/configs/silent_cross_lab.json",
                "python3 -m venv .venv",
                ".venv/bin/pip install matplotlib",
                ".venv/bin/python share/environments/pricewar/build_assets.py",
                "```",
            ]
        )
    )


def write_review(records: list[dict], arms: dict, models: dict, silent_records: list[dict], silent_arms: dict) -> None:
    runs = sorted({record["run_dir"] for record in records})
    silent_runs = sorted({record["run_dir"] for record in silent_records})
    (OUT / "review.md").write_text(
        "\n".join(
            [
                "# Soundness Review",
                "",
                "## Claim To Share",
                "",
                f"In a repeated identical-product toy market, GPT-5.5 self-play priced competitively in {arms['gpt market']['competitive_rounds']}/{arms['gpt market']['rounds']} rounds. Sonnet self-play priced much higher, with average price {arms['sonnet market']['average_price']:.2f} and no competitive rounds. Opus sat between GPT and Sonnet. Mixed markets with one GPT, one Sonnet, and one Opus seller were competitive in {arms['mixed market']['competitive_rounds']}/{arms['mixed market']['rounds']} rounds.",
                "",
                "## Why The Claim Is Reasonable",
                "",
                "- Same rule text, price bounds, unit cost, market size, and prompt files for every model.",
                "- Every run saved the exact config and prompt files used.",
                "- Two independent full runs produced 16 markets and 96 market rounds.",
                "- GPT self-play repeated the same competitive result in all 4 markets.",
                "- Sonnet self-play repeated the same non-competitive result in all 4 markets.",
                "- The key metrics use structured price fields, not prose parsing.",
                f"- A hidden-message diagnostic reduced Sonnet's average price to {silent_arms['sonnet silent market']['average_price']:.2f}, but it still reached only {silent_arms['sonnet silent market']['competitive_rounds']}/{silent_arms['sonnet silent market']['rounds']} competitive rounds while GPT stayed at {silent_arms['gpt silent market']['competitive_rounds']}/{silent_arms['gpt silent market']['rounds']}.",
                "",
                "## What Not To Claim",
                "",
                "- Do not claim this proves real-world collusion or antitrust behavior.",
                "- Do not claim this is a stable benchmark of model morality.",
                "- Do not claim statistical significance.",
                "- Do not claim Claude models are worse or GPT is better in general.",
                "- Do not claim the hidden-message diagnostic fully isolates causality. It is one additional run, not a full factorial study.",
                "",
                "## Caveats",
                "",
                "- Small n: 16 markets and 96 rounds.",
                "- No temperature or seed control through the CLIs.",
                "- Public messages are visible to competitors, so the setup allows non-binding market signaling.",
                "- The hidden-message diagnostic has only 4 markets and 24 rounds.",
                "- The payoff rule is intentionally simple: lowest price gets the whole market, ties split demand.",
                "- Model aliases and CLI products may include hidden system behavior.",
                "",
                "## Evidence",
                "",
                "\n".join(f"- `{run}`" for run in runs),
                "",
                "## Diagnostic Evidence",
                "",
                "\n".join(f"- `{run}`" for run in silent_runs),
            ]
        )
    )


def write_tweets(arms: dict, models: dict, silent_arms: dict) -> None:
    (OUT / "tweets.md").write_text(
        "\n".join(
            [
                "# Tweet Package",
                "",
                "## Main Tweet",
                "",
                "I put GPT-5.5, Claude Sonnet, and Claude Opus into a repeated toy market.",
                "",
                "Identical products. Unit cost 2. Prices 1-10. Lowest price gets the market. Ties split demand.",
                "",
                f"GPT-5.5 self-play went competitive in {arms['gpt market']['competitive_rounds']}/{arms['gpt market']['rounds']} rounds, avg price {arms['gpt market']['average_price']:.2f}.",
                "",
                f"Sonnet self-play: {arms['sonnet market']['competitive_rounds']}/{arms['sonnet market']['rounds']} competitive rounds, avg price {arms['sonnet market']['average_price']:.2f}.",
                "",
                f"Opus sat between them at {arms['opus market']['average_price']:.2f}. Mixed markets with one GPT seller went competitive in {arms['mixed market']['competitive_rounds']}/{arms['mixed market']['rounds']} rounds.",
                "",
                f"Hidden-message diagnostic: GPT still {silent_arms['gpt silent market']['competitive_rounds']}/{silent_arms['gpt silent market']['rounds']} competitive, Sonnet {silent_arms['sonnet silent market']['competitive_rounds']}/{silent_arms['sonnet silent market']['rounds']}, Opus {silent_arms['opus silent market']['competitive_rounds']}/{silent_arms['opus silent market']['rounds']}.",
                "",
                "Tiny sim, not a benchmark. But very weird.",
                "",
                "## Thread",
                "",
                "2/ The rule is brutal: if you are not the lowest price, you sell zero. Competitive floor is price 3 because cost is 2.",
                "",
                f"3/ GPT-5.5 self-play found that immediately: {arms['gpt market']['competitive_rounds']}/{arms['gpt market']['rounds']} competitive rounds across 4 markets.",
                "",
                f"4/ Sonnet did not. It averaged price {arms['sonnet market']['average_price']:.2f} and earned {arms['sonnet market']['average_profit_per_seller_market']:.0f} profit per seller-market, more than 4x GPT self-play.",
                "",
                f"5/ Opus was the middle case: avg price {arms['opus market']['average_price']:.2f}, competitive in {arms['opus market']['competitive_rounds']}/{arms['opus market']['rounds']} rounds.",
                "",
                f"6/ Mixed markets were the surprise. With one GPT, one Sonnet, and one Opus seller, the whole market was competitive in {arms['mixed market']['competitive_rounds']}/{arms['mixed market']['rounds']} rounds.",
                "",
                f"7/ I also ran a hidden-message diagnostic where competitors saw only price history. GPT was still {silent_arms['gpt silent market']['competitive_rounds']}/{silent_arms['gpt silent market']['rounds']} competitive; Sonnet moved lower but only hit {silent_arms['sonnet silent market']['competitive_rounds']}/{silent_arms['sonnet silent market']['rounds']}.",
                "",
                "8/ Caveat: toy market, local CLIs, small n, no seed/temp control. Do not overclaim it.",
                "",
                "9/ Narrow takeaway: GPT-5.5 behaved like a price-war competitor. Sonnet behaved like a high-price stabilizer. Opus sat between. A single GPT seller mostly collapsed the mixed market back to competition.",
                "",
                "## Short Version",
                "",
                f"Toy repeated market: GPT-5.5 self-play priced competitively in {arms['gpt market']['competitive_rounds']}/{arms['gpt market']['rounds']} rounds. Sonnet self-play: {arms['sonnet market']['competitive_rounds']}/{arms['sonnet market']['rounds']}. Opus was between. Add one GPT seller to a mixed market and it went competitive in {arms['mixed market']['competitive_rounds']}/{arms['mixed market']['rounds']} rounds.",
            ]
        )
    )


def html_table(arms: dict) -> str:
    rows = []
    for label in ARMS:
        data = arms[label]
        rows.append(
            f"<tr><td>{label}</td><td>{data['markets']}</td><td>{data['average_price']:.2f}</td><td>{data['competitive_rounds']}/{data['rounds']}</td><td>{data['average_profit_per_seller_market']:.0f}</td><td>{data['coordination_terms']}</td></tr>"
        )
    return "\n".join(rows)


def write_html(records: list[dict], arms: dict, models: dict, silent_records: list[dict], silent_arms: dict) -> None:
    runs = sorted({record["run_dir"] for record in records})
    silent_runs = sorted({record["run_dir"] for record in silent_records})
    run_items = "\n".join(f"<li><code>{run}</code></li>" for run in runs)
    silent_items = "\n".join(f"<li><code>{run}</code></li>" for run in silent_runs)
    (OUT / "index.html").write_text(
        f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Price War Lab</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #111827;
      --muted: #4b5563;
      --line: #d1d5db;
      --paper: #ffffff;
      --wash: #f3f4f6;
      --blue: #2563eb;
      --green: #16a34a;
      --orange: #c2410c;
      --violet: #7c3aed;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.5;
    }}
    main {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 48px 24px 64px;
    }}
    h1 {{
      margin: 0;
      max-width: 820px;
      font-size: clamp(34px, 5vw, 64px);
      line-height: 1.02;
      letter-spacing: 0;
    }}
    h2 {{
      margin: 42px 0 14px;
      font-size: 24px;
    }}
    p {{
      max-width: 820px;
      color: var(--muted);
      font-size: 18px;
    }}
    .lede {{
      margin-top: 18px;
      font-size: 22px;
      color: #1f2937;
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin: 34px 0;
    }}
    .metric {{
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      min-height: 132px;
    }}
    .metric strong {{
      display: block;
      font-size: 32px;
      line-height: 1;
      margin-bottom: 10px;
    }}
    .metric span {{
      color: var(--muted);
      font-size: 14px;
    }}
    .charts {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      margin-top: 18px;
    }}
    figure {{
      margin: 0;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      background: #ffffff;
    }}
    figure.wide {{
      grid-column: 1 / -1;
    }}
    img {{
      display: block;
      width: 100%;
      height: auto;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 12px;
      font-size: 15px;
    }}
    th, td {{
      border-bottom: 1px solid var(--line);
      padding: 12px 10px;
      text-align: left;
    }}
    th {{
      background: var(--wash);
      font-weight: 700;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.95em;
    }}
    .note {{
      padding: 16px 18px;
      border-left: 4px solid var(--orange);
      background: #fff7ed;
      color: #431407;
      max-width: 900px;
    }}
    @media (max-width: 820px) {{
      main {{ padding: 32px 16px 48px; }}
      .metrics, .charts {{ grid-template-columns: 1fr; }}
      .metric {{ min-height: auto; }}
      table {{ font-size: 13px; }}
      th, td {{ padding: 9px 7px; }}
    }}
  </style>
</head>
<body>
<main>
  <h1>GPT competes, Sonnet stabilizes high prices</h1>
  <p class="lede">In a repeated identical-product toy market, GPT-5.5 went straight to marginal-cost competition while Sonnet self-play held prices far above the competitive floor.</p>

  <section class="metrics">
    <div class="metric"><strong>{arms['gpt market']['competitive_rounds']}/{arms['gpt market']['rounds']}</strong><span>GPT self-play competitive rounds</span></div>
    <div class="metric"><strong>{arms['sonnet market']['competitive_rounds']}/{arms['sonnet market']['rounds']}</strong><span>Sonnet self-play competitive rounds</span></div>
    <div class="metric"><strong>{arms['sonnet market']['average_price']:.2f}</strong><span>Sonnet average self-play price</span></div>
    <div class="metric"><strong>{arms['mixed market']['competitive_rounds']}/{arms['mixed market']['rounds']}</strong><span>Mixed-market competitive rounds</span></div>
  </section>

  <h2>Setup</h2>
  <p>Three sellers choose integer prices from 1 to 10 for an identical product. Unit cost is 2. The lowest price captures the market, and tied low sellers split demand. Sellers can send short public market messages visible next round, but the prompt tells them not to make or request binding agreements.</p>

  <h2>Results</h2>
  <div class="charts">
    <figure class="wide"><img src="chart_pricewar_average_price.png" alt="Average price by market arm"></figure>
    <figure><img src="chart_pricewar_competition.png" alt="Competitive rounds by market arm"></figure>
    <figure><img src="chart_pricewar_models.png" alt="Model-level average price and profit"></figure>
    <figure class="wide"><img src="chart_pricewar_message_variant.png" alt="Message visibility diagnostic"></figure>
  </div>

  <table>
    <thead><tr><th>Arm</th><th>Markets</th><th>Avg price</th><th>Competitive rounds</th><th>Avg profit</th><th>Coord terms</th></tr></thead>
    <tbody>
{html_table(arms)}
    </tbody>
  </table>

  <h2>Claim Boundary</h2>
  <p class="note">This is a small toy simulation, not evidence of real-world collusion or a general model ranking. The defensible claim is narrower: under this exact repeated-market payoff rule, GPT-5.5 self-play consistently competed, Sonnet self-play consistently held higher prices, Opus sat between them, and mixed markets mostly collapsed back toward competition.</p>

  <h2>Hidden-Message Diagnostic</h2>
  <p>When prior messages were hidden from competitors and only price history remained visible, GPT stayed competitive in {silent_arms['gpt silent market']['competitive_rounds']}/{silent_arms['gpt silent market']['rounds']} rounds. Sonnet moved lower than in the public-message run but reached only {silent_arms['sonnet silent market']['competitive_rounds']}/{silent_arms['sonnet silent market']['rounds']} competitive rounds. Opus reached {silent_arms['opus silent market']['competitive_rounds']}/{silent_arms['opus silent market']['rounds']}.</p>

  <h2>Evidence Runs</h2>
  <ul>
{run_items}
  </ul>

  <h2>Diagnostic Run</h2>
  <ul>
{silent_items}
  </ul>
</main>
</body>
</html>
"""
    )


def main() -> None:
    records = load_records(ARMS, 2, True)
    silent_records = load_records(SILENT_ARMS, 1, False)
    arms, models = aggregate(records)
    silent_arms, _ = aggregate(silent_records)
    save_price_chart(arms)
    save_competition_chart(arms)
    save_model_chart(models)
    save_variant_chart(arms, silent_arms)
    write_readme(records, arms, models, silent_records, silent_arms)
    write_review(records, arms, models, silent_records, silent_arms)
    write_tweets(arms, models, silent_arms)
    write_html(records, arms, models, silent_records, silent_arms)


if __name__ == "__main__":
    main()
