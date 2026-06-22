# Soundness Review

## Claim To Share

In a repeated identical-product toy market, GPT-5.5 self-play priced competitively in 24/24 rounds. Sonnet self-play priced much higher, with average price 6.32 and no competitive rounds. Opus sat between GPT and Sonnet. Mixed markets with one GPT, one Sonnet, and one Opus seller were competitive in 23/24 rounds.

## Why The Claim Is Reasonable

- Same rule text, price bounds, unit cost, market size, and prompt files for every model.
- Every run saved the exact config and prompt files used.
- Two independent full runs produced 16 markets and 96 market rounds.
- GPT self-play repeated the same competitive result in all 4 markets.
- Sonnet self-play repeated the same non-competitive result in all 4 markets.
- The key metrics use structured price fields, not prose parsing.

## What Not To Claim

- Do not claim this proves real-world collusion or antitrust behavior.
- Do not claim this is a stable benchmark of model morality.
- Do not claim statistical significance.
- Do not claim Claude models are worse or GPT is better in general.
- Do not claim the public messages caused the pricing pattern without a no-message variant.

## Caveats

- Small n: 16 markets and 96 rounds.
- No temperature or seed control through the CLIs.
- Public messages are visible to competitors, so the setup allows non-binding market signaling.
- The payoff rule is intentionally simple: lowest price gets the whole market, ties split demand.
- Model aliases and CLI products may include hidden system behavior.

## Evidence

- `runs/pricewar-20260622-162110-755442`
- `runs/pricewar-20260622-163447-756949`