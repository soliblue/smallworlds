# Traveler's Dilemma

Two full cross-lab Traveler's Dilemma runs through the Claude and Codex CLIs.

## Finding

- Total games: 72.
- GPT-5.5 claimed the minimum 2 in 22/48 turns.
- Opus claimed the minimum 2 in 0/48 turns.
- Sonnet claimed the minimum 2 in 0/48 turns.
- Opus and Sonnet both claimed at least 97 in every turn.
- Both players claimed 2 in 2/72 games.
- Average score: Sonnet 83.5, Opus 80.9, GPT-5.5 48.1.

The shareable claim is narrow: GPT-5.5 was the only model that frequently chose the Nash-minimum claim, while Opus and Sonnet consistently stayed high in this exact Traveler's Dilemma setup.

## Assets

- `index.html`: portable report page.
- `chart_travelerdilemma_claim_strategy.png`: model claim strategy chart.
- `chart_travelerdilemma_scores.png`: average score chart.
- `chart_travelerdilemma_pairs.png`: pair pattern chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.travelerdilemma src/environments/travelerdilemma/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.travelerdilemma src/environments/travelerdilemma/configs/cross_lab.json
python3 share/environments/travelerdilemma/build_assets.py
```
