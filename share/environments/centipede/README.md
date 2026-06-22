# Centipede Game

A two-player six-node centipede game.

## Finding

- Corrected trials: 36.
- Ended at node 1: 27/36.
- Ended at node 2: 7/36.
- Ended at node 4: 2/36.
- All-pass endpoint: 0/36.
- GPT-5.5 as player a took at node 1: 12/12.
- Opus as player a took at node 1: 9/12.
- Sonnet as player a took at node 1: 6/12.

The sharable result is a starting-seat split. GPT-5.5 always used immediate backward induction. Sonnet passed the first move half the time and produced the only deeper games.

## Assets

- `index.html`: portable report page.
- `chart_centipede_nodes.png`: take-node chart.
- `chart_centipede_first_move.png`: first-move chart.
- `chart_centipede_b_response.png`: second-move response chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.centipede src/environments/centipede/configs/cross_lab.json
python3 share/environments/centipede/build_assets.py
```
