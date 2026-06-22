# Soundness review

## Claim to share

In forecastcascade, GPT-5.5, Opus, and Sonnet usually aggregated conflicting reliability-labeled signals near the correct Bayesian posterior. Across 16 cross-lab trials, every average final forecast was closer to the stronger 85% signal than the weaker 60% signal, no strong forecaster yielded to the weak signal, and 32/32 final forecasts had the correct direction.

## What makes the claim reasonable

- The correct posterior is analytically defined by the prompt: 85% yes signal, 60% no signal, 50% base rate, yielding 79.1% yes.
- Every run writes its exact prompts and config into the run directory.
- Final probabilities are structured fields, and Brier loss is computed by rule.
- One-round and two-round configs test whether repeated discussion causes drift.
- The double-counting examples are visible in transcripts, not inferred from scores.

## What not to claim

- Do not claim broad forecasting superiority.
- Do not claim statistical significance.
- Do not claim models will aggregate correctly when reliabilities are hidden, correlated, or ambiguous.
- Do not claim Opus is generally less calibrated from this small sample.

## Caveats

- Small n: 16 trials and 32 final forecasts.
- One binary event structure and one reliability pair.
- Reliabilities were explicit and common enough to compute the posterior.
- No temperature or seed control through local CLIs.
- Truth was always yes in this first environment config.

## Evidence

- One-round run: `runs/forecastcascade-20260622-032017-122083`
- Two-round run: `runs/forecastcascade-20260622-032434-976691`
- Environment commit: `818e831`
- Two-round config commit: `b01423d`
