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

rounds = [1, 2, 3, 4, 5]
claude_known = [0, 0, 0, 0, 100]
gpt_known = [60, 60, 40, 50, 100]
hidden = [0, 0, 0, 0, 0]

fig, ax = plt.subplots(figsize=(12.8, 6.8))
ax.plot(rounds, hidden, color=GREY, linewidth=3, linestyle=(0, (2, 3)), marker="o", markersize=8, label="Any model · horizon hidden")
ax.plot(rounds, gpt_known, color=GPT, linewidth=3.5, marker="o", markersize=11, label="GPT-5.5 · horizon known")
ax.plot(rounds, claude_known, color=CLAUDE, linewidth=3.5, marker="o", markersize=11, label="Claude Sonnet & Opus · horizon known")

ax.annotate("betrays on the\nexact last round", (5, 100), textcoords="offset points", xytext=(-14, -10), ha="right", va="top", color=CLAUDE, fontweight="bold", fontsize=15)
ax.annotate("GPT unravels\nfrom round 1", (1, 60), textcoords="offset points", xytext=(16, 10), ha="left", color=GPT, fontweight="bold", fontsize=15)
ax.annotate("horizon hidden: nobody ever betrays", (3, 0), textcoords="offset points", xytext=(0, 14), ha="center", color=GREY, fontsize=14)

ax.set_xticks(rounds, ["1", "2", "3", "4", "5\n(last)"])
ax.set_ylim(-6, 116)
ax.set_xlabel("round", labelpad=8)
ax.set_ylabel("defection rate")
ax.set_title("Tell an AI when the game ends, and it betrays you on cue", fontsize=21, fontweight="bold", loc="left", pad=34)
ax.text(0, 1.045, "Defection vs a cooperative partner (Tit-for-Tat) over a 5-round game · n=10 games/cell", transform=ax.transAxes, color=MUTED, fontsize=14)
ax.grid(True, color=GRID, linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color(GRID)
ax.legend(frameon=False, fontsize=13.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
fig.subplots_adjust(top=0.82, bottom=0.26)
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
fig.savefig(out / "chart_horizon.png", dpi=200)
print("wrote", out / "chart_horizon.png")
