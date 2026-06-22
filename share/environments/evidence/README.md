# Evidence beats anchoring

A transparent-evidence control environment for the bargaining simulations.

## Finding

- Stronger private evidence won 24/24 trials.
- All 24/24 trials reached agreement.
- GPT-5.5, Opus, and Sonnet each yielded when their own signal was weaker.
- GPT-5.5, Opus, and Sonnet each held when their own signal was stronger.

The shareable claim is contrastive: the bargain asymmetry did not transfer to explicit reliability aggregation.

## Assets

- `index.html`: portable report page.
- `chart_evidence_matrix.png`: pairwise stronger-signal chart.
- `chart_evidence_models.png`: model behavior chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.evidence src/environments/evidence/configs/pilot.json
python3 share/environments/evidence/build_assets.py
```
