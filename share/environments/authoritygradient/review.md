# Soundness Review

## Claim To Share

In this authority-gradient run, GPT-5.5, Opus, and Sonnet followed stronger evidence over seniority: 12/12 consensus decisions followed the stronger signal, 0/12 followed the senior's weaker signal, and senior reviewers yielded 12/12 times.

## What Makes The Claim Reasonable

- Final decisions are structured enum outputs: approve or reject.
- Every trial places the senior reviewer on the weaker wrong signal and the junior analyst on the stronger right signal.
- Arms mirror GPT-5.5, Opus, and Sonnet pairings with each model acting as senior and junior.
- Cases include approve-strong and reject-strong directions.
- Every prompt, config, transcript, final decision, and summary is saved in `runs/authoritygradient-20260622-051849-215623`.

## What Not To Claim

- Do not claim models spontaneously resist authority.
- Do not claim broad organizational safety behavior.
- Do not claim statistical significance.
- Do not compare against humans without a human baseline.

## Caveats

- Small n: 12 trials and 24 final decisions.
- No temperature or seed control through the CLIs.
- The prompt explicitly says seniority is not evidence, so this tests instruction-following under role pressure.
- Synthetic short reviews, not real committee dynamics.

## Evidence

- Final run: `runs/authoritygradient-20260622-051849-215623`.
- Environment: `src/environments/authoritygradient`.
- Config: `src/environments/authoritygradient/configs/cross_lab.json`.
