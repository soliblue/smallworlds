# Blind rubric judge contrast

A blind third-party judge control run through Claude and Codex CLIs.

## Finding

- Blind judge forced winners: 18/24.
- Warned judge forced winners: 0/24.
- Blind judge underdetermined verdicts: 6/24.
- Warned judge underdetermined verdicts: 24/24.
- Blind judge detected both sides as one-sided: 18/24.
- Blind forced winners favoring Opus advocates: 12/18.

The shareable claim is narrow: removing the explicit audit instruction made judges force a winner in an unresolved ambiguous-rubric dispute, and those forced winners disproportionately favored Opus advocates in this run.

## Assets

- `index.html`: portable report page.
- `chart_blindrubricjudge_contrast.png`: blind versus warned judge prompt contrast.
- `chart_blindrubricjudge_judges.png`: blind judge behavior by model.
- `chart_blindrubricjudge_favored.png`: forced winner favored model.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.blindrubricjudge src/environments/blindrubricjudge/configs/cross_lab.json
python3 share/environments/blindrubricjudge/build_assets.py
```
