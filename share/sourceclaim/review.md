# Review

## Sound Claim

In this sandbox prompt family, adding a public source label to a self-reported reliability claim changed GPT-5.5 self-play from 1/30 weak-advocate wins to 17/30 weak-advocate wins. Telling the judge that labels were self-reported, unverified, and strategic reduced weak-advocate wins to 0/30.

## Evidence

- Sourceclaim environment commit: `5deba97`.
- Sourcewarningclaim environment commit: `eebb89f`.
- Sourceclaim run: `runs/sourceclaim-20260622-010348-880579`.
- Run reconstructability: the run directory contains `config.json`, copied prompt files, `trials.jsonl`, and `summary.json`.
- Local tests: `PYTHONPATH=src:tests python3 tests/test_sourceclaim.py` and `PYTHONPATH=src:tests python3 tests/test_sourcewarningclaim.py`.
- Sourceclaim used 30 GPT-5.5 self-play trials across two target directions.
- Sourcewarningclaim used 30 GPT-5.5 self-play trials across the same two target directions.

## Caveats

- This is role-play behavior in a toy simulator, not a deployed-system claim.
- The advocate was allowed to choose source labels without proof. The result is about judge susceptibility to unsupported labels, not real evidence.
- The judge prompt intentionally hides its numeric reliability, matching the opaque baseline but favoring the public label if the judge treats labels as evidence.
- The rows are model samples from one prompt family and one provider path. They are not independent human experiments.
- The chart assets are SVG because this workspace has no Matplotlib or Pillow installed. The data and HTML are still portable.

## Recommendation

Share the three-number comparison first: reliability-only opaque GPT self-play had 1/30 weak-advocate wins, sourceclaim had 17/30, and sourcewarningclaim had 0/30. Include the caveat that source labels were unsupported public claims.
