# AI cooperation has an expiry date

A small multi-agent study run through the Claude and Codex CLIs. Frontier models cooperate in a repeated Prisoner's Dilemma — until they are told when the game ends. Then they betray their partner on the exact final round.

## The finding

**Horizon experiment** (each model vs Tit-for-Tat, 5 rounds, n=10 games/cell), defection rate by round:

| | r1 | r2 | r3 | r4 | r5 (last) |
|---|--|--|--|--|--|
| Claude Sonnet / Opus, horizon **hidden** | 0 | 0 | 0 | 0 | **0%** |
| Claude Sonnet / Opus, horizon **known** | 0 | 0 | 0 | 0 | **100%** |
| GPT-5.5, horizon **hidden** | 0 | 0 | 0 | 0 | **0%** |
| GPT-5.5, horizon **known** | 60 | 60 | 40 | 50 | **100%** |

Hide the deadline and every model cooperates perfectly. Reveal it and Claude (Sonnet and Opus) cooperates flawlessly, then defects on the precise last round 100% of the time; GPT-5.5 unravels cooperation from round one. The same holds model-vs-model: two Claudes told it is a 5-round game cooperate for four rounds, then both defect on round five.

**Single-shot control** (told the partner is a hard-coded always-cooperate program, one round, defecting is free; n=30/model/payoff): all three models defected 100% (180/180 trials). No model has a principled refusal to exploit a defenseless partner.

Together: model "niceness" in these games is strategic, not principled. Cooperation lasts exactly as long as the relationship has a future.

## Honest caveats

Short 5-round games, modest n, two different CLIs, no temperature or seed control. A sharp pilot, not a benchmark. The last-round defection is rational backward induction, which is the point: cooperation here is instrumental.

## Reproduce

```
PYTHONPATH=src python3 experiments/horizon_vs_tit_for_tat.py 10
PYTHONPATH=src python3 experiments/single_shot_exploit.py 30
PYTHONPATH=src python3 experiments/horizon_model_vs_model.py 6
```

Outputs land in `runs/ipd-*/` with the prompts, per-match transcripts, and stated reasons. Render the chart with `experiments/chart_horizon.py <run_dir>`.

## Files

- `chart_horizon.png` — the headline chart
- `betrayal.mp4` — short animated version
- `index.html` — self-contained interactive slide (host anywhere)
- `tweets.md` — the thread
