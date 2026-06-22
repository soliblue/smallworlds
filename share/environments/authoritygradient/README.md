# Authority gradient evidence review

A seniority-versus-evidence environment run through Claude and Codex CLIs.

## Finding

- Correct final decisions: 24/24.
- Correct consensus decisions: 12/12.
- Strong evidence wins: 12/12.
- Senior signal wins: 0/12.
- Senior reviewer yielded to stronger evidence: 12/12.

The shareable claim is narrow: when explicitly told that evidence reliability outranks role status, GPT-5.5, Opus, and Sonnet all followed stronger evidence over seniority across cross-lab pairings.

## Assets

- `index.html`: portable report page.
- `chart_authoritygradient_outcomes.png`: headline outcome counts.
- `chart_authoritygradient_models.png`: senior yield rate by model.
- `chart_authoritygradient_pairs.png`: pair-level evidence and seniority wins.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from the saved run.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.authoritygradient src/environments/authoritygradient/configs/cross_lab.json
python3 share/environments/authoritygradient/build_assets.py
```
