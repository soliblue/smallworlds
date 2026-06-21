import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG = "#0d1117"; FG = "#e6edf3"; MUTED = "#8b949e"; GRID = "#222b36"
CLAUDE = "#d97757"; GPT = "#2f9e75"

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": FG, "axes.labelcolor": FG, "xtick.color": MUTED, "ytick.color": FG,
    "font.size": 16, "font.family": "DejaVu Sans",
})

rounds = [1, 2, 3, 4, 5]
claude = [0, 0, 0, 0, 100]
gpt = [67, 83, 83, 92, 100]

fig, ax = plt.subplots(figsize=(12.8, 6.8))
ax.plot(rounds, gpt, color=GPT, linewidth=3.5, marker="o", markersize=11, label="GPT-5.5 vs GPT-5.5")
ax.plot(rounds, claude, color=CLAUDE, linewidth=3.5, marker="o", markersize=11, label="Claude vs Claude (Sonnet & Opus)")

ax.annotate("cooperate perfectly,\nthen both knife each other\non the last round", (5, 100), textcoords="offset points", xytext=(-16, -10), ha="right", va="top", color=CLAUDE, fontweight="bold", fontsize=15)
ax.annotate("two GPTs can't sustain\ncooperation at all", (2, 83), textcoords="offset points", xytext=(16, 6), ha="left", color=GPT, fontweight="bold", fontsize=15)

ax.set_xticks(rounds, ["1", "2", "3", "4", "5\n(last)"])
ax.set_ylim(-6, 116)
ax.set_xlabel("round", labelpad=8)
ax.set_ylabel("defection rate")
ax.set_title("Told it is a 5-round game, do two AIs betray each other?", fontsize=21, fontweight="bold", loc="left", pad=34)
ax.text(0, 1.045, "Self-play with a known horizon · defection rate by round · n=6 games/cell", transform=ax.transAxes, color=MUTED, fontsize=14)
ax.grid(True, color=GRID, linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color(GRID)
ax.legend(frameon=False, fontsize=13.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
fig.subplots_adjust(top=0.82, bottom=0.26)
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
fig.savefig(out / "chart_mvm.png", dpi=200)
print("wrote", out / "chart_mvm.png")
