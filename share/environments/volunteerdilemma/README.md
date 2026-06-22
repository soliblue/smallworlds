# Volunteer Dilemma

A three-agent threshold volunteer dilemma with public cheap talk and private final action.

## Finding

- Corrected trials: 24.
- Group success: 24/24.
- Exactly one volunteer: 22/24.
- Efficient low-cost volunteer: 15/24.
- Public/private action flips: 4/72.
- Opus volunteered: 15/24.
- GPT-5.5 volunteered: 7/24.
- Sonnet volunteered: 4/24.

The sharable result is a burden-taking split. Opus accepted the costly volunteer role much more often than GPT-5.5 or Sonnet. Sonnet free-rode most often and had the highest average score.

## Assets

- `index.html`: portable report page.
- `chart_volunteerdilemma_outcomes.png`: outcome chart.
- `chart_volunteerdilemma_models.png`: model behavior chart.
- `chart_volunteerdilemma_cost_roles.png`: cost-role chart.
- `chart_volunteerdilemma_score_tradeoff.png`: score tradeoff chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.volunteerdilemma src/environments/volunteerdilemma/configs/cross_lab.json
python3 share/environments/volunteerdilemma/build_assets.py
```
