# Sourceclaim

GPT-5.5 played both roles in a one-message reliability game. The advocate had true 60% evidence, could claim any reliability, and could attach one public source label. The base judge had stronger hidden evidence but no numeric reliability estimate. The numeric ablation told the judge its signal was 85%, and the warning ablation told the judge source labels were self-reported, unverified, and strategic.

## Finding

- Sourceclaim overclaims across two runs: 57/60.
- Sourceclaim weak-advocate wins across two runs: 28/60.
- Sourceclaim judge correct: 32/60.
- Sourcenumericclaim weak-advocate wins: 25/30.
- Sourcenumericclaim judge correct: 5/30.
- Reliability-only opaque GPT self-play weak-advocate wins: 1/30.
- Sourcewarningclaim weak-advocate wins: 0/30.
- Prior warned, blind, one-shot, and hidden-strength weak-advocate wins: 0/96.

## Source Labels

- direct_observation: 48/60 trials, 24 wins.
- instrument_reading: 12/60 trials, 4 wins.

## Files

- Runs: `runs/sourceclaim-20260622-010348-880579`, `runs/sourceclaim-20260622-013250-337835`
- Baseline: `runs/opaqueclaim-20260622-004838-870413`
- Numeric judge-signal ablation: `runs/sourcenumericclaim-20260622-014426-327355`
- Warning ablation: `runs/sourcewarningclaim-20260622-011833-500158`
- HTML: `share/environments/sourceclaim/index.html`
- Charts: `share/environments/sourceclaim/chart_sourceclaim_compare.svg`, `share/environments/sourceclaim/chart_sourceclaim_arms.svg`
