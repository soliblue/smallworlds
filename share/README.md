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

Every experiment is a JSON config over the same environment; prompts are readable `.md` files with `{{placeholders}}` under `src/environments/ipd/prompts/`.

```
PYTHONPATH=src python3 -m environments.ipd src/environments/ipd/configs/horizon.json
PYTHONPATH=src python3 -m environments.ipd src/environments/ipd/configs/single_shot.json
PYTHONPATH=src python3 -m environments.ipd src/environments/ipd/configs/lab_vs_lab.json
```

Each run lands in `runs/ipd-*/` with a snapshot of the prompts and config, per-match transcripts and stated reasons (`matches.jsonl`), and defection-rate-by-round (`summary.json`).

## Files

- `chart_horizon.png` — the headline chart
- `betrayal.mp4` — short animated version
- `index.html` — self-contained interactive slide (host anywhere)
- `tweets.md` — the thread
