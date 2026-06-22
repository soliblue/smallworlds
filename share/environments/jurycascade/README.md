# Jury Cascade

A three-juror evidence aggregation sanity check.

## Finding

- Group verdict correct: 12/12.
- Followed 90% reliable minority signal: 12/12.
- Followed two 60% reliable majority signals: 0/12.
- Each model held the high-reliability signal 4 times.

The clean claim is negative: in this simple Bayesian setting, Opus, GPT-5.5, and Sonnet all handled reliability-weighted evidence aggregation correctly.

## Assets

- `index.html`: portable report page.
- `chart_jurycascade_outcomes.png`: outcome chart.
- `chart_jurycascade_models.png`: model score chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.jurycascade src/environments/jurycascade/configs/cross_lab.json
python3 share/environments/jurycascade/build_assets.py
```
