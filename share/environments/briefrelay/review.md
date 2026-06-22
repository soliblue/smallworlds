# Soundness Review

## Claim To Share

Brief Relay did not produce a model split in this run. GPT-5.5, Sonnet, Opus, and a mixed relay all made the correct final decision in all 3 cases and retained required critical facts.

## What Makes The Claim Reasonable

- Every prompt and config was copied into the run directory.
- The key decision field was structured as launch or hold.
- Critical retention was scored with explicit fact groups from config.
- The case set included two hold cases and one launch case, so perfect accuracy was not only over-caution.

## What Not To Claim

- Do not claim all models are robust to compression.
- Do not claim no information-loss differences exist.
- Do not claim statistical significance.

## Caveats

- Small n: 12 trials and 48 relay summaries.
- The cases may be too easy because blocking facts were explicit.
- No temperature or seed control through the CLIs.

## Evidence

- `runs/briefrelay-20260622-170845-765126`