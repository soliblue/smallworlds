# Soundness Review

## Claim To Share

In this clean evidence aggregation pilot, all three model families followed one 90% reliable minority signal over two 60% reliable majority signals. Group verdicts were correct in 12/12 trials.

## What Makes The Claim Reasonable

- The high-reliability signal was assigned equally to Opus, GPT-5.5, and Sonnet.
- The truth direction was balanced: 6 yes cases and 6 no cases.
- Public probabilities, final probabilities, verdicts, Brier scores, prompts, and configs are saved.

## What Not To Claim

- Do not claim this distinguishes the models.
- Do not claim broad epistemic reliability.
- Do not claim real jury behavior.

## Caveats

- Small n: 12 trials.
- The arithmetic is intentionally easy: one 90% signal versus two 60% signals gives an 80/20 posterior if signals are independent.
- No seed or temperature control through the CLIs.

## Evidence

- `runs/jurycascade-20260622-113306-245191`.
