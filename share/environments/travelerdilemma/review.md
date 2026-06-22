# Soundness Review

## Claim To Share

In this Traveler's Dilemma setup, GPT-5.5 frequently selected the minimum claim while Opus and Sonnet did not. Across 72 games, GPT-5.5 claimed 2 in 22/48 turns. Opus and Sonnet claimed 2 in 0/48 and 0/48 turns. Opus and Sonnet claimed at least 97 in every turn.

## What Makes The Claim Reasonable

- The environment is rule-based and computes scores from structured integer claims.
- Role order and pairings are mirrored across GPT-5.5, Opus, and Sonnet.
- Every run writes exact configs, prompts, trials, reasons, and summaries to disk.
- Two full cross-lab runs were used; the smoke run was excluded.
- The main comparison is based on structured claims, not prose interpretation.

## What Not To Claim

- Do not claim GPT-5.5 is globally more game-theoretic.
- Do not claim Opus or Sonnet are irrational.
- Do not claim statistical significance.
- Do not claim high claims are generally better outside this rule setup.

## Caveats

- Small n: 72 games and 144 model turns.
- No temperature or seed control through the CLIs.
- One minimum, maximum, and bonus setting: minimum 2, maximum 100, bonus 2.
- Two different CLI products may have different hidden sampling or system behavior.
- The minimum claim sometimes wins locally but often scores poorly in absolute terms.

## Evidence

- Full run: `runs/travelerdilemma-20260622-135408-774595`.
- Full run: `runs/travelerdilemma-20260622-142159-861697`.
