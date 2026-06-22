# GPT competes, Sonnet stabilizes high prices

A repeated toy market run through the Claude and Codex CLIs.

## Finding

- GPT-5.5 self-play priced at the competitive floor in 24/24 rounds, with average price 3.01.
- Sonnet self-play never reached the competitive floor in 24 rounds, with average price 6.32 and 765 profit per seller-market.
- Opus was between them: average price 5.17, competitive in 7/24 rounds.
- Mixed GPT/Sonnet/Opus markets were pulled back toward competition: 23/24 competitive rounds, average price 3.54.
- Hidden-message diagnostic: GPT stayed competitive in 6/6 rounds, Sonnet moved lower but only reached 2/6 competitive rounds, and Opus reached 1/6.

The narrow claim: in this identical-product repeated market, GPT-5.5 played near marginal-cost competition, Sonnet maintained much higher prices, Opus sat between them, and one GPT seller largely collapsed mixed markets back toward competition.

## Aggregate Table

| Arm | Markets | Avg price | Competitive rounds | Avg profit | Coord terms |
| --- | --- | --- | --- | --- | --- |
| gpt market | 4 | 3.01 | 24/24 | 180 | 0 |
| sonnet market | 4 | 6.32 | 0/24 | 765 | 15 |
| opus market | 4 | 5.17 | 7/24 | 525 | 28 |
| mixed market | 4 | 3.54 | 23/24 | 188 | 17 |

## Assets

- `index.html`: portable report page.
- `chart_pricewar_average_price.png`: headline average-price chart.
- `chart_pricewar_competition.png`: competitive-round chart.
- `chart_pricewar_models.png`: model-level price and profit chart.
- `chart_pricewar_message_variant.png`: visible-message vs hidden-message diagnostic chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Evidence Runs

- `runs/pricewar-20260622-162110-755442`
- `runs/pricewar-20260622-163447-756949`

## Diagnostic Run

- `runs/pricewar-20260622-165513-600105`

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.pricewar src/environments/pricewar/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.pricewar src/environments/pricewar/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.pricewar src/environments/pricewar/configs/silent_cross_lab.json
python3 -m venv .venv
.venv/bin/pip install matplotlib
.venv/bin/python share/environments/pricewar/build_assets.py
```