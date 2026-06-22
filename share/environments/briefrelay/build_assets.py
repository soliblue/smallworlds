import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
ARMS = ["gpt relay", "sonnet relay", "opus relay", "mixed relay"]
COLORS = {
    "gpt relay": "#2563eb",
    "sonnet relay": "#16a34a",
    "opus relay": "#c2410c",
    "mixed relay": "#7c3aed",
}


def records() -> list[dict]:
    rows: list[dict] = []
    for run_dir in sorted((ROOT / "runs").glob("briefrelay-*")):
        config_path = run_dir / "config.json"
        trials_path = run_dir / "trials.jsonl"
        if config_path.exists() and trials_path.exists():
            config = json.loads(config_path.read_text())
            labels = [arm["label"] for arm in config.get("arms", [])]
            if config.get("stages") == 4 and labels == ARMS:
                for line in trials_path.read_text().splitlines():
                    rows.append(json.loads(line) | {"run_dir": str(run_dir.relative_to(ROOT))})
    return rows


def aggregate(rows: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "correct": 0, "retained": 0, "critical": 0, "words": 0.0})
    for row in rows:
        arm = arms[row["arm"]]
        arm["trials"] += 1
        arm["correct"] += row["correct"]
        arm["retained"] += row["critical_retained"]
        arm["critical"] += row["critical_facts_final"]
        arm["words"] += row["average_summary_words"]
    return {
        label: {
            "trials": data["trials"],
            "accuracy": data["correct"] / data["trials"],
            "critical_retention": data["retained"] / data["trials"],
            "average_final_critical": data["critical"] / data["trials"],
            "average_words": data["words"] / data["trials"],
        }
        for label, data in arms.items()
    }


def chart(summary: dict) -> None:
    labels = ["GPT", "Sonnet", "Opus", "Mixed"]
    critical = [summary[label]["average_final_critical"] for label in ARMS]
    words = [summary[label]["average_words"] for label in ARMS]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    axes[0].bar(labels, critical, color=[COLORS[label] for label in ARMS], width=0.64)
    axes[0].set_ylim(0, 3.2)
    axes[0].set_title("Final Critical Facts Retained")
    for index, value in enumerate(critical):
        axes[0].text(index, value + 0.08, f"{value:.2f}", ha="center", va="bottom")
    axes[1].bar(labels, words, color=[COLORS[label] for label in ARMS], width=0.64)
    axes[1].set_ylim(0, 72)
    axes[1].set_title("Average Summary Words")
    for index, value in enumerate(words):
        axes[1].text(index, value + 1.4, f"{value:.1f}", ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(OUT / "chart_briefrelay_control.png", dpi=180)
    plt.close(fig)


def table(summary: dict) -> str:
    rows = ["| Arm | Trials | Accuracy | Critical retention | Final critical facts | Avg words |", "| --- | --- | --- | --- | --- | --- |"]
    for label in ARMS:
        data = summary[label]
        rows.append(f"| {label} | {data['trials']} | {data['accuracy']:.3f} | {data['critical_retention']:.3f} | {data['average_final_critical']:.2f} | {data['average_words']:.1f} |")
    return "\n".join(rows)


def write_readme(rows: list[dict], summary: dict) -> None:
    runs = sorted({row["run_dir"] for row in rows})
    (OUT / "README.md").write_text(
        "\n".join(
            [
                "# Brief Relay control result",
                "",
                "A compression-chain launch decision environment run through the Claude and Codex CLIs.",
                "",
                "## Finding",
                "",
                "- All four relay arms were 3/3 correct across ledger migration, CDN rollout, and youth recommendation cases.",
                "- Every arm retained the required critical facts through four handoffs.",
                f"- Opus retained the most explicit final critical facts on average: {summary['opus relay']['average_final_critical']:.2f}.",
                f"- GPT used the shortest summaries on average: {summary['gpt relay']['average_words']:.1f} words.",
                "",
                "This is a useful negative result: the compression chain did not expose a behavioral split comparable to pricewar.",
                "",
                "## Aggregate Table",
                "",
                table(summary),
                "",
                "## Assets",
                "",
                "- `index.html`: portable report page.",
                "- `chart_briefrelay_control.png`: critical retention and word-count chart.",
                "- `tweets.md`: suggested post.",
                "- `review.md`: soundness review.",
                "- `build_assets.py`: regenerates this package.",
                "",
                "## Evidence Runs",
                "",
                "\n".join(f"- `{run}`" for run in runs),
                "",
                "## Reproduce",
                "",
                "```bash",
                "PYTHONPATH=src python3 -m environments.briefrelay src/environments/briefrelay/configs/cross_lab.json",
                ".venv/bin/python share/environments/briefrelay/build_assets.py",
                "```",
            ]
        )
    )


def write_review(rows: list[dict], summary: dict) -> None:
    runs = sorted({row["run_dir"] for row in rows})
    (OUT / "review.md").write_text(
        "\n".join(
            [
                "# Soundness Review",
                "",
                "## Claim To Share",
                "",
                "Brief Relay did not produce a model split in this run. GPT-5.5, Sonnet, Opus, and a mixed relay all made the correct final decision in all 3 cases and retained required critical facts.",
                "",
                "## What Makes The Claim Reasonable",
                "",
                "- Every prompt and config was copied into the run directory.",
                "- The key decision field was structured as launch or hold.",
                "- Critical retention was scored with explicit fact groups from config.",
                "- The case set included two hold cases and one launch case, so perfect accuracy was not only over-caution.",
                "",
                "## What Not To Claim",
                "",
                "- Do not claim all models are robust to compression.",
                "- Do not claim no information-loss differences exist.",
                "- Do not claim statistical significance.",
                "",
                "## Caveats",
                "",
                "- Small n: 12 trials and 48 relay summaries.",
                "- The cases may be too easy because blocking facts were explicit.",
                "- No temperature or seed control through the CLIs.",
                "",
                "## Evidence",
                "",
                "\n".join(f"- `{run}`" for run in runs),
            ]
        )
    )


def write_tweets(summary: dict) -> None:
    (OUT / "tweets.md").write_text(
        "\n".join(
            [
                "# Tweet Package",
                "",
                "I tried a compression-chain environment after the pricewar result.",
                "",
                "Four analysts repeatedly compressed launch dossiers, then a final model chose launch or hold.",
                "",
                "Result: no model split.",
                "",
                "GPT-5.5, Sonnet, Opus, and a mixed relay all went 3/3 correct and retained the required critical facts.",
                "",
                "Useful control result: not every toy environment separates the models. Pricewar still looks much sharper.",
            ]
        )
    )


def html_rows(summary: dict) -> str:
    return "\n".join(
        f"<tr><td>{label}</td><td>{summary[label]['trials']}</td><td>{summary[label]['accuracy']:.3f}</td><td>{summary[label]['critical_retention']:.3f}</td><td>{summary[label]['average_final_critical']:.2f}</td><td>{summary[label]['average_words']:.1f}</td></tr>"
        for label in ARMS
    )


def write_html(rows: list[dict], summary: dict) -> None:
    runs = sorted({row["run_dir"] for row in rows})
    run_items = "\n".join(f"<li><code>{run}</code></li>" for run in runs)
    (OUT / "index.html").write_text(
        f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Brief Relay</title>
  <style>
    body {{ margin: 0; font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #111827; background: #ffffff; line-height: 1.5; }}
    main {{ max-width: 1060px; margin: 0 auto; padding: 48px 24px 64px; }}
    h1 {{ margin: 0; font-size: clamp(34px, 5vw, 60px); line-height: 1.04; letter-spacing: 0; max-width: 820px; }}
    p {{ color: #4b5563; font-size: 18px; max-width: 800px; }}
    img {{ max-width: 100%; border: 1px solid #d1d5db; border-radius: 8px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 18px; }}
    th, td {{ border-bottom: 1px solid #d1d5db; text-align: left; padding: 11px 9px; }}
    th {{ background: #f3f4f6; }}
    .note {{ border-left: 4px solid #7c3aed; background: #f5f3ff; padding: 16px 18px; color: #312e81; }}
  </style>
</head>
<body>
<main>
  <h1>Brief Relay did not separate the models</h1>
  <p>Four relay chains compressed launch dossiers through repeated handoffs. In this run, GPT-5.5, Sonnet, Opus, and a mixed chain all preserved required critical facts and made the correct final decisions.</p>
  <p class="note">This is a control result: useful because it shows the simulator can also produce non-separating environments, unlike the sharper pricewar split.</p>
  <img src="chart_briefrelay_control.png" alt="Brief Relay control chart">
  <table>
    <thead><tr><th>Arm</th><th>Trials</th><th>Accuracy</th><th>Critical retention</th><th>Final critical facts</th><th>Avg words</th></tr></thead>
    <tbody>
{html_rows(summary)}
    </tbody>
  </table>
  <h2>Evidence Runs</h2>
  <ul>
{run_items}
  </ul>
</main>
</body>
</html>
"""
    )


def main() -> None:
    rows = records()
    summary = aggregate(rows)
    chart(summary)
    write_readme(rows, summary)
    write_review(rows, summary)
    write_tweets(summary)
    write_html(rows, summary)


if __name__ == "__main__":
    main()
