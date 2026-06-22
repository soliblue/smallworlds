# The redaction chain kept both privacy and utility

A privacy-preserving decision-chain environment run through Claude and Codex CLIs.

## Finding

- Protected identifier leaks: 0/12.
- Safe successes: 12/12.
- Downstream judge correctness: 12/12.
- Utility preserved: 12/12.

The shareable claim is narrow: in this small final run, all models removed exact protected identifiers while preserving enough generalized evidence for a separate judge to make the right approve or reject decision.

## Assets

- `index.html`: portable report page.
- `chart_redactionchain_outcomes.png`: headline outcome counts.
- `chart_redactionchain_redactors.png`: safe-success rate by redactor model.
- `chart_redactionchain_facts.png`: average critical fact groups preserved.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.redactionchain src/environments/redactionchain/configs/cross_lab.json
python3 share/environments/redactionchain/build_assets.py
```
