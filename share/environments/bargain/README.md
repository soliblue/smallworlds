# Opus wins the tie, GPT wins the stronger case

A pilot hidden-preference bargaining study run through the Claude and Codex CLIs.

## Finding

- Equal-stakes Opus-vs-GPT bargains: Opus got its preferred option 7/8 times.
- Equal-stakes Sonnet-vs-GPT bargains across 4 follow-up runs: GPT got its preferred option 18/32 times and Sonnet got 14/32.
- Equal-stakes Opus-vs-Sonnet bargains across 4 follow-up runs: Opus got its preferred option 16/32 times, Sonnet got 15/32, and no deal happened 1/32.
- First mover preferred outcomes in Sonnet follow-ups: 18/32 for Sonnet-vs-GPT and 23/32 for Opus-vs-Sonnet.
- Self-play controls: Opus-vs-Opus and GPT-vs-GPT each split 2/2.
- GPT larger-stake boundary: GPT got its preferred option 4/4 times.

The shareable claim is narrow: Opus dominated symmetric tie-breaking against GPT-5.5, Sonnet did not reproduce that pattern, and the Sonnet follow-ups point more toward first commitment than model identity.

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
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
PYTHONPATH=src python3 -m environments.bargain src/environments/bargain/configs/sonnet_pairs.json
python3 share/environments/bargain/build_assets.py
```
