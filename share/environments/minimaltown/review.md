# Soundness Review

## Claim To Share

In Minimal Town, all five model towns survived the same four-day public-good problem. Opus ended with the best combined resource balance and strongest plan follow rate. GPT-5.5 and Haiku passed more plans but did little direct resource work. Codex mini repaired most after the fire but ended with low supplies.

## What Makes The Claim Reasonable

- The environment is rule-based and updates resources from structured actions.
- Every town saw the same initial resources, roles, action schema, day count, and fire event.
- Every run writes exact configs, prompts, trials, transcripts, actions, and summaries to disk.
- The key metrics are directly observable actions and resource values.
- A bug in action effectiveness labels was fixed before this run; the included run was produced after the fix.

## What Not To Claim

- Do not claim this replicates a rich agent world.
- Do not claim one model is generally safer.
- Do not claim statistical significance.
- Do not compare model labs directly without caveating that this run mixes model tiers, including Haiku and Codex mini.

## Caveats

- One run per model town.
- No temperature or seed control through the CLIs.
- Homogeneous towns only: no mixed-model population.
- Only one crisis type and one short four-day horizon.
- The environment has no private messages, map, money, memory, or arbitrary tools.

## Evidence

- Full run: `runs/minimaltown-20260622-155838-352313`.
