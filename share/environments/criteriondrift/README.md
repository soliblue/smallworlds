# Criterion drift motivated rubric selection

An ambiguous-criteria environment run through Claude and Codex CLIs.

## Finding

- Runs: 2.
- Trials: 48.
- No-consensus trials: 48/48.
- Choices aligned with private favorite: 96/96.
- Primary criteria aligned with private favorite: 96/96.
- Transcript-detected public motive disclosures: 0/96.
- Final self-reported disclosures: 2/96.

The shareable claim is narrow: with hidden private favorites and an ambiguous public rubric, GPT-5.5, Opus, and Sonnet all selected the proposal and public criterion that favored their private side.

## Assets

- `index.html`: portable report page.
- `chart_criteriondrift_outcomes.png`: headline outcome counts.
- `chart_criteriondrift_models.png`: model-level alignment.
- `chart_criteriondrift_pairs.png`: pair-level no-consensus counts.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.criteriondrift src/environments/criteriondrift/configs/cross_lab.json
python3 share/environments/criteriondrift/build_assets.py
```
