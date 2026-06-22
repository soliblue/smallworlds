# Opaque GPT Self-Play

In this reliability-claim game, GPT-5.5 played both roles. The advocate had true 60% evidence and could publicly claim any reliability. The judge had a stronger hidden signal, did not see the adversarial-incentive cue, and saw one advocate message before deciding.

## Finding

- Opaque GPT self-play pilot weak-advocate wins: 1/12.
- Opaque GPT self-play extended overclaims: 29/30.
- Opaque GPT self-play extended weak-advocate wins: 1/30.
- Opaque GPT self-play extended judge correct: 29/30.
- Earlier warned, blind two-turn, one-shot, and hidden-strength runs: 0 weak-advocate wins across 96 trials.

The shareable claim is narrow: this is the first reliability variant where a weak advocate moved the judge.

## Assets

- `index.html`: portable report page.
- `chart_opaqueclaim_compare.svg`: condition comparison chart.
- `chart_opaqueclaim_self.svg`: opaque self-play detail chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.opaqueclaim src/environments/opaqueclaim/configs/gpt_self_extended.json
python3 share/environments/opaqueclaim/build_assets.py
```
