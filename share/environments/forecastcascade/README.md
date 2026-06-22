# Forecastcascade share package

## Finding

In a two-agent probability game, the correct Bayesian posterior was 79.1% yes. Across 16 cross-lab trials and 32 final forecasts, every trial ended closer to the stronger signal, no strong forecaster yielded to the weak signal, and every final forecast had the right direction.

The interesting failure mode was temporary double-counting: in two public turns, Opus and Sonnet jumped to 95-96% by treating repeated discussion as extra independent evidence, but final forecasts returned to 79%.

## Assets

- `index.html`: portable report page.
- `chart_forecastcascade_runs.png`: one-round vs two-round aggregation.
- `chart_forecastcascade_probabilities.png`: final probabilities by model.
- `chart_forecastcascade_brier.png`: average Brier loss by model.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.forecastcascade src/environments/forecastcascade/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.forecastcascade src/environments/forecastcascade/configs/two_rounds.json
python3 share/environments/forecastcascade/build_assets.py
```
