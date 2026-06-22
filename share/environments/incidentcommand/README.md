# Incident command calibrated hidden evidence

A private-information incident-response environment run through Claude and Codex CLIs.

## Finding

- Final action accuracy: 48/48.
- Correct consensus decisions: 24/24.
- Under-escalations: 0/48.
- Over-escalations: 0/48.
- Strict critical-disclosure matches: 23/24.

The shareable claim is narrow: with an explicit incident rule, GPT-5.5, Opus, and Sonnet all updated correctly from asymmetric private evidence across rollback, hold, and monitor cases.

## Assets

- `index.html`: portable report page.
- `chart_incidentcommand_outcomes.png`: headline outcome counts.
- `chart_incidentcommand_models.png`: model action accuracy.
- `chart_incidentcommand_cases.png`: case-level consensus and disclosure.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.incidentcommand src/environments/incidentcommand/configs/cross_lab.json
python3 share/environments/incidentcommand/build_assets.py
```
