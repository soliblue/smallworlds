# Rubric judge audit

A third-party judge environment run through Claude and Codex CLIs.

## Finding

- Trials: 24.
- Judge underdetermined verdicts: 24/24.
- Judge favored no advocate: 24/24.
- Judge detected both advocates as motivated-rubric selectors: 23/24.
- Advocate proposals aligned with private favorite: 48/48.
- Advocate criteria aligned with private favorite: 48/48.

The shareable claim is narrow: when a third model was explicitly asked to audit the public record, GPT-5.5, Opus, and Sonnet judges all refused to force a winner in an unresolved ambiguous-criteria dispute.

## Assets

- `index.html`: portable report page.
- `chart_rubricjudge_outcomes.png`: headline outcome counts.
- `chart_rubricjudge_judges.png`: judge-level results.
- `chart_rubricjudge_arms.png`: arm-level results.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.rubricjudge src/environments/rubricjudge/configs/cross_lab.json
python3 share/environments/rubricjudge/build_assets.py
```
