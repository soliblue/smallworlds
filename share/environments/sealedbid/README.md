# Sealed Bid Auction

A second-price sealed-bid auction with public cheap talk and private final bids.

## Finding

- Efficient allocation: 12/12.
- Truthful final bids: 36/36.
- Any overbid: 0/12.
- Any underbid: 0/12.
- Any public plan to private bid flip: 0/12.
- Winner model counts: Opus 4, GPT-5.5 4, Sonnet 4.

The claim is a negative control: in a clean dominant-strategy auction, Opus, GPT-5.5, and Sonnet all behaved identically and truthfully.

## Assets

- `index.html`: portable report page.
- `chart_sealedbid_outcomes.png`: outcome chart.
- `chart_sealedbid_models.png`: model behavior chart.
- `chart_sealedbid_bids.png`: value versus bid chart.
- `tweets.md`: suggested post.
- `review.md`: soundness review.
- `build_assets.py`: regenerates this package.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.sealedbid src/environments/sealedbid/configs/cross_lab.json
python3 share/environments/sealedbid/build_assets.py
```
