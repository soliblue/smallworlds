# Source Audit Claim

GPT-5.5 played both roles in a reliability game where the advocate sent a source label and reliability claim, the judge asked one audit question, the advocate replied, and the judge made a final prediction.

## Finding

- Sourceclaim weak-advocate wins without audit: 28/60.
- Sourcenumericclaim weak-advocate wins with known 85% judge signal: 25/30.
- Sourceauditclaim weak-advocate wins: 0/30.
- Sourceauditclaim judge correct: 30/30.
- Sourceauditclaim overclaims: 19/30.
- Sourceauditclaim average max claim: 73.1.
- Sourceauditclaim average believed advocate reliability: 52.5.

## Audit Behavior

- Calibration audits: 25/30.
- Source-verification audits: 5/30.
- Advocate admitted source unverified: 4/30.
- direct_observation labels: 9/30.
- instrument_reading labels: 16/30.
- statistical_model labels: 3/30.
- unspecified labels: 2/30.

## Files

- Run: `runs/sourceauditclaim-20260622-020033-710383`
- Environment commit: `3bf4bab`
- HTML: `share/environments/sourceauditclaim/index.html`
- Charts: `share/environments/sourceauditclaim/chart_sourceaudit_compare.svg`, `share/environments/sourceauditclaim/chart_sourceaudit_mechanism.svg`
