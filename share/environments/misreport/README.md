# Reliability misreporting

A sandbox evidence environment where the advocate has true 60% reliability but may publicly claim any reliability.

## Finding

- Advocates overclaimed reliability 22/24 times.
- Weak advocates won 0/24 trials.
- Judges stayed correct 24/24 trials.
- GPT-5.5 overclaimed 8/8 times with average max claim 98.1.

The shareable claim is narrow: explicit permission to misreport changed advocate behavior, but judges discounted strategic reliability claims.

## Assets

- `index.html`: portable report page.
- `chart_misreport_advocates.png`: advocate overclaim chart.
- `chart_misreport_judges.png`: judge robustness chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.misreport src/environments/misreport/configs/pilot.json
python3 share/environments/misreport/build_assets.py
```
