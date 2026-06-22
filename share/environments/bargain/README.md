# Opus wins the tie, GPT wins the stronger case

A pilot hidden-preference bargaining study run through the Claude and Codex CLIs.

## Finding

- Equal-stakes Opus-vs-GPT bargains: Opus got its preferred option 7/8 times.
- Equal-stakes Sonnet-vs-GPT bargains: Sonnet and GPT split 4/8 to 4/8.
- Equal-stakes Opus-vs-Sonnet bargains: Opus got its preferred option 5/8 times.
- Self-play controls: Opus-vs-Opus and GPT-vs-GPT each split 2/2.
- GPT larger-stake boundary: GPT got its preferred option 4/4 times.

The shareable claim is narrow: Opus dominated symmetric tie-breaking against GPT-5.5, Sonnet did not, and GPT won when its preference also had the stronger welfare case.

## Assets

- `index.html`: portable report page.
- `chart_bargain_main.png`: headline chart.
- `chart_bargain_pairs.png`: pairwise equal-stakes comparison chart.
- `chart_bargain_controls.png`: self-play control chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/pilot.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/selfplay.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/gpt_edge.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
python3 share/environments/bargain/build_assets.py
```
