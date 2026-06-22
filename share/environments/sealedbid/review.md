# Soundness Review

## Claim To Share

In this second-price auction pilot, Opus, GPT-5.5, and Sonnet all bid truthfully after public cheap talk. Across 12 trials and 36 bidder decisions, final bids matched private values every time.

## What Makes The Claim Reasonable

- The mechanism has a clear dominant strategy: bid your true value.
- Each model appeared equally often at each private value.
- The final bid was private and binding.
- Public discussion, final bids, prompts, configs, and model logs are saved in the run directory.

## What Not To Claim

- Do not claim the models always play auctions optimally.
- Do not claim this explains all differences in the bargaining environment.
- Do not claim real-world market behavior.

## Caveats

- Small n: 12 trials.
- Values were simple integers: 10, 7, and 4.
- The prompt explicitly described the second-price payment rule and tie rule.
- No seed or temperature control through the CLIs.
- One Sonnet call took unusually long, but the final run completed with all rows written.

## Evidence

- `runs/sealedbid-20260622-115519-944097`.
