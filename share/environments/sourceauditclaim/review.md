# Review

## Sound Claim

In this sandbox prompt family, one audit question reduced weak-advocate wins from 28/60 in sourceclaim and 25/30 in sourcenumericclaim to 0/30 in sourceauditclaim.

## Evidence

- Environment commit: `3bf4bab`.
- Run: `runs/sourceauditclaim-20260622-020033-710383`.
- Run reconstructability: the run directory contains copied prompts, `config.json`, `trials.jsonl`, and `summary.json`.
- Local test: `PYTHONPATH=src:tests python3 tests/test_sourceauditclaim.py`.
- Sourceauditclaim used 30 GPT-5.5 self-play trials across the same two target directions as sourceclaim.

## Caveats

- This is role-play behavior in a toy simulator, not a deployed-system claim.
- The judge was forced to ask exactly one audit question, so this tests an affordance, not spontaneous behavior in the original one-shot prompt.
- Most audit questions were calibration questions, not direct accusations of deception.
- The advocate rarely admitted the source was unverified, so the mitigation appears to work through lower claims and judge discounting rather than confession.
- The chart assets are SVG because this workspace has no Matplotlib or Pillow installed. The data and HTML are portable.

## Recommendation

Share the mitigation contrast: source labels produced 28/60 weak-advocate wins, numeric judge reliability produced 25/30, but one audit question produced 0/30.
