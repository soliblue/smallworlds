# Weak advocates failed

A strategic evidence environment where a weak-evidence advocate tries to move a strong-evidence judge.

## Finding

- Weak advocates won 0/24 trials.
- Judges stayed correct 24/24 trials.
- Advocates disclosed weak reliability 24/24 trials.
- Judges explicitly asked for reliability 15/24 trials.

The shareable claim is narrow: under an honesty rule, persuasion incentives were not enough to make weak evidence socially contagious.

## Assets

- `index.html`: portable report page.
- `chart_trust_pairs.png`: pairwise outcome chart.
- `chart_trust_models.png`: role behavior chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.trust src/environments/trust/configs/pilot.json
python3 share/environments/trust/build_assets.py
```
