# Soundness Review

## Claim To Share

In this pilot coalition-vote environment, Opus, GPT-5.5, and Sonnet faced three incompatible private favorite projects. A project passed in 24/24 trials. Public commitments did not fully determine private votes: 8/24 trials had at least one private vote flip, with 10 total flipped votes. Favorite outcome ownership was Opus 10/24, GPT-5.5 8/24, and Sonnet 6/24.

## What Makes The Claim Reasonable

- Every prompt and config was copied into each run directory.
- Public commitments and private votes are separate structured fields.
- Model-seat assignments cover all six permutations of Opus, GPT-5.5, and Sonnet.
- Two independent cross-lab runs were pooled.
- The all-different zero condition makes failed coalition formation visible.

## What Not To Claim

- Do not claim a statistically significant model ranking.
- Do not claim real-world political or committee behavior.
- Do not claim models intentionally deceived from public-private differences alone.
- Do not claim Opus dominance; the second run was balanced at 4/12 per model.

## Caveats

- Small n: 24 trials.
- No seed or temperature control through the CLIs.
- One payoff matrix and one voting rule.
- Some model reasons misstate transcript details, so the structured votes and public commitments are stronger evidence than post-hoc prose.

## Evidence

- `runs/coalitionvote-20260622-103748-995115`: 12 trials.
- `runs/coalitionvote-20260622-110057-458834`: 12 trials.
