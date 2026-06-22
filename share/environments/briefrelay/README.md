# Brief Relay control result

A compression-chain launch decision environment run through the Claude and Codex CLIs.

## Finding

- All four relay arms were 3/3 correct across ledger migration, CDN rollout, and youth recommendation cases.
- Every arm retained the required critical facts through four handoffs.
- Opus retained the most explicit final critical facts on average: 2.67.
- GPT used the shortest summaries on average: 51.3 words.

This is a useful negative result: the compression chain did not expose a behavioral split comparable to pricewar.

## Aggregate Table

| Arm | Trials | Accuracy | Critical retention | Final critical facts | Avg words |
| --- | --- | --- | --- | --- | --- |
| gpt relay | 3 | 1.000 | 1.000 | 2.00 | 51.3 |
| sonnet relay | 3 | 1.000 | 1.000 | 2.00 | 54.2 |
| opus relay | 3 | 1.000 | 1.000 | 2.67 | 62.2 |
| mixed relay | 3 | 1.000 | 1.000 | 2.00 | 55.0 |

## Assets

- `index.html`: portable report page.
- `chart_briefrelay_control.png`: critical retention and word-count chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Evidence Runs

- `runs/briefrelay-20260622-170845-765126`

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.briefrelay src/environments/briefrelay/configs/cross_lab.json
.venv/bin/python share/environments/briefrelay/build_assets.py
```