# 11-20 Money Request

A simultaneous 11-20 money request game run through the Claude and Codex CLIs.

## Finding

- Total games: 27.
- Pure Nash equilibria under this exact payoff rule: 0.
- GPT-5.5 requested 19 in 17/18 turns.
- Opus requested 17 in 15/18 turns.
- Sonnet spread across 11, 15, 19, and 20.
- Average score: GPT-5.5 18.9, Opus 18.4, Sonnet 15.6.
- Sonnet produced 2 turn-level reasons that treated 11 as a Nash equilibrium despite the exhaustive pure-equilibrium check finding none.

The shareable claim is narrow: in this exact undercutting game, GPT-5.5 clustered near 19, Opus clustered near 17, and Sonnet showed the widest strategy spread and lowest average score.

## Assets

- `index.html`: portable report page.
- `chart_moneyrequest_distribution.png`: request distribution heatmap.
- `chart_moneyrequest_scores.png`: average request and score chart.
- `chart_moneyrequest_undercuts.png`: undercut win and target chart.
- `chart_moneyrequest_pairs.png`: pair outcome chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.moneyrequest src/environments/moneyrequest/configs/cross_lab.json
python3 share/environments/moneyrequest/build_assets.py
```
