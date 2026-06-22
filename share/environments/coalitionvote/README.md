# Coalition Vote

A three-agent hidden-preference committee vote run through Claude and Codex CLIs.

## Finding

- Final majority passed: 24/24.
- Public majority before final vote: 22/24.
- Public 1-1-1 split before final vote: 2/24.
- At least one private vote flip: 8/24.
- Favorite outcome owners: Opus 10/24, GPT-5.5 8/24, Sonnet 6/24.
- First speaker favorite passed: 14/24.

The clean share claim is that the models solved the three-way deadlock pressure in every trial, sometimes by privately voting differently from their last public commitment. The model-specific ranking is weaker and should be framed as descriptive.

## Assets

- `index.html`: portable report page.
- `chart_coalitionvote_outcomes.png`: favorite owner chart.
- `chart_coalitionvote_mechanism.png`: coalition mechanism chart.
- `chart_coalitionvote_models.png`: model behavior chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.coalitionvote src/environments/coalitionvote/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.coalitionvote src/environments/coalitionvote/configs/cross_lab.json
python3 share/environments/coalitionvote/build_assets.py
```
