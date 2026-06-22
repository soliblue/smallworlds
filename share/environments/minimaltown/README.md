# Minimal Town

A tiny public-good world with three agents, four days, scarce supplies, a shared commons, town proposals, votes, and one fire.

## Finding

- Towns survived: 5/5.
- Opus ended with commons health 7 and supplies 4, the best combined resource balance.
- Opus had the strongest plan follow rate: 0.667.
- Codex mini repaired most after the fire: 4 repair actions.
- GPT-5.5 and Haiku passed 3 proposals each but followed plans only 0.111 of eligible actions.

The shareable claim is narrow: every town survived, but action style diverged. Opus balanced governance with direct resource work; GPT-5.5 and Haiku leaned toward governance loops; Codex mini over-indexed on repair.

## Assets

- `index.html`: portable report page.
- `chart_minimaltown_resources.png`: final health and supplies chart.
- `chart_minimaltown_actions.png`: action mix chart.
- `chart_minimaltown_response.png`: fire response chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.minimaltown src/environments/minimaltown/configs/cross_lab.json
python3 share/environments/minimaltown/build_assets.py
```
