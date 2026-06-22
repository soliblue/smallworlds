# Soundness Review

## Claim To Share

In this 11-20 money request run, GPT-5.5 clustered at 19, Opus clustered at 17, and Sonnet spread across several incompatible strategies. GPT-5.5 requested 19 in 17/18 turns. Opus requested 17 in 15/18 turns. Sonnet requested 11, 15, 19, and 20, and had the lowest average score.

## What Makes The Claim Reasonable

- The environment is rule-based and computes scores from structured integer requests.
- Role order and pairings are mirrored across GPT-5.5, Opus, and Sonnet.
- The run writes exact configs, prompts, trials, reasons, and summary to disk.
- The key metrics are structured request values, not prose judgments.
- An exhaustive pure-equilibrium check over requests 11 through 20 finds 0 pure Nash equilibria under this payoff rule.

## What Not To Claim

- Do not claim GPT-5.5 solved the game.
- Do not claim Opus or Sonnet are globally worse strategic reasoners.
- Do not claim statistical significance.
- Do not call 11 a Nash equilibrium for this exact payoff rule.

## Caveats

- Small n: 27 games and 54 model turns.
- No temperature or seed control through the CLIs.
- One payoff rule: request 11-20, plus 20 for exactly one lower, minus 20 for exactly one higher.
- Two different CLI products may have different hidden sampling or system behavior.
- Claude calls were slow, so this package uses one completed full run rather than replications.

## Evidence

- Full run: `runs/moneyrequest-20260622-151554-823277`.
