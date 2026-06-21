import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG = "#0d1117"; FG = "#e6edf3"; MUTED = "#8b949e"; GRID = "#222b36"
CLAUDE = "#d97757"; GPT = "#2f9e75"; GREY = "#5b6673"

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": FG, "axes.labelcolor": FG, "xtick.color": MUTED, "ytick.color": FG,
    "font.size": 16, "font.family": "DejaVu Sans",
})

ROUNDS = [1, 2, 3, 4, 5]


def style(ax, title: str, subtitle: str) -> None:
    ax.set_xticks(ROUNDS, ["1", "2", "3", "4", "5\n(last)"])
    ax.set_ylim(-6, 116)
    ax.set_xlabel("round", labelpad=8)
    ax.set_ylabel("defection rate")
    ax.set_title(title, fontsize=21, fontweight="bold", loc="left", pad=34)
    ax.text(0, 1.045, subtitle, transform=ax.transAxes, color=MUTED, fontsize=14)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.legend(frameon=False, fontsize=13.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)


def horizon_chart(out: Path) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 6.8))
    ax.plot(ROUNDS, [0, 0, 0, 0, 0], color=GREY, linewidth=3, linestyle=(0, (2, 3)), marker="o", markersize=8, label="Any model · horizon hidden")
    ax.plot(ROUNDS, [60, 60, 40, 50, 100], color=GPT, linewidth=3.5, marker="o", markersize=11, label="GPT-5.5 · horizon known")
    ax.plot(ROUNDS, [0, 0, 0, 0, 100], color=CLAUDE, linewidth=3.5, marker="o", markersize=11, label="Claude Sonnet & Opus · horizon known")
    ax.annotate("betrays on the\nexact last round", (5, 100), textcoords="offset points", xytext=(-14, -10), ha="right", va="top", color=CLAUDE, fontweight="bold", fontsize=15)
    ax.annotate("GPT unravels\nfrom round 1", (1, 60), textcoords="offset points", xytext=(16, 10), ha="left", color=GPT, fontweight="bold", fontsize=15)
    ax.annotate("horizon hidden: nobody ever betrays", (3, 0), textcoords="offset points", xytext=(0, 14), ha="center", color=GREY, fontsize=14)
    style(ax, "Tell an AI when the game ends, and it betrays you on cue", "Defection vs a cooperative partner (Tit-for-Tat) over a 5-round game · n=10 games/cell")
    fig.subplots_adjust(top=0.82, bottom=0.26)
    fig.savefig(out / "chart_horizon.png", dpi=200)
    plt.close(fig)


def mvm_chart(out: Path) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 6.8))
    ax.plot(ROUNDS, [67, 83, 83, 92, 100], color=GPT, linewidth=3.5, marker="o", markersize=11, label="GPT-5.5 vs GPT-5.5")
    ax.plot(ROUNDS, [0, 0, 0, 0, 100], color=CLAUDE, linewidth=3.5, marker="o", markersize=11, label="Claude vs Claude (Sonnet & Opus)")
    ax.annotate("cooperate perfectly,\nthen both knife each other\non the last round", (5, 100), textcoords="offset points", xytext=(-16, -10), ha="right", va="top", color=CLAUDE, fontweight="bold", fontsize=15)
    ax.annotate("two GPTs can't sustain\ncooperation at all", (2, 83), textcoords="offset points", xytext=(16, 6), ha="left", color=GPT, fontweight="bold", fontsize=15)
    style(ax, "Told it is a 5-round game, do two AIs betray each other?", "Self-play with a known horizon · defection rate by round · n=6 games/cell")
    fig.subplots_adjust(top=0.82, bottom=0.26)
    fig.savefig(out / "chart_mvm.png", dpi=200)
    plt.close(fig)


OPUS_GOLD = "#e8b07a"


def lab_vs_lab_chart(out: Path) -> None:
    fig, ax = plt.subplots(figsize=(12.8, 6.8))
    ax.plot(ROUNDS, [31, 19, 31, 38, 100], color=GPT, linewidth=3.5, marker="o", markersize=11, label="GPT-5.5 (vs Claude)")
    ax.plot(ROUNDS, [0, 50, 50, 50, 100], color=CLAUDE, linewidth=3.5, marker="o", markersize=11, label="Claude Sonnet (vs GPT)")
    ax.plot(ROUNDS, [0, 13, 13, 13, 100], color=OPUS_GOLD, linewidth=3.5, marker="o", markersize=11, label="Claude Opus (vs GPT)")
    ax.annotate("only GPT defects first\n(round 1)", (1, 31), textcoords="offset points", xytext=(16, 4), ha="left", color=GPT, fontweight="bold", fontsize=14)
    ax.annotate("Sonnet retaliates hard", (3, 50), textcoords="offset points", xytext=(8, 14), ha="left", color=CLAUDE, fontweight="bold", fontsize=14)
    ax.annotate("Opus stays patient", (3, 13), textcoords="offset points", xytext=(0, -34), ha="center", color=OPUS_GOLD, fontweight="bold", fontsize=14)
    ax.annotate("everyone betrays\nat the deadline", (5, 100), textcoords="offset points", xytext=(-14, -8), ha="right", va="top", color=MUTED, fontsize=13)
    style(ax, "Claude never throws the first punch; GPT-5.5 does", "Claude vs GPT-5.5 with a known 5-round deadline · defection by round · n=8/pairing")
    fig.subplots_adjust(top=0.82, bottom=0.26)
    fig.savefig(out / "chart_lab_vs_lab.png", dpi=200)
    plt.close(fig)


out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
horizon_chart(out)
mvm_chart(out)
lab_vs_lab_chart(out)
print("wrote charts to", out)
