# Soundness Review

## Claim To Share

In two cross-lab centipede runs, GPT-5.5 took immediately in 12/12 player-a starts, Opus in 9/12, and Sonnet in 6/12. Sonnet produced the only node-4 games.

## What Makes The Claim Reasonable

- Each model appeared 12 times as player a and 12 times as player b.
- The prompt explicitly identified the player label.
- The payoff table was fully visible to both players.
- Prompts, configs, histories, actions, reasons, and scores are saved.

## What Not To Claim

- Do not claim broad cooperation or trustworthiness.
- Do not claim human-like centipede behavior.
- Do not claim later cooperation survives indefinitely; no trial reached the all-pass endpoint.

## Caveats

- Small n: 36 trials.
- Fixed six-node payoff table.
- No seed or temperature control through the CLIs.
- The first move can end the trial, so player b is unobserved in many rows.

## Evidence

- `runs/centipede-20260622-133614-764142`.
- `runs/centipede-20260622-134237-330967`.
