# One-Shot Claim Simulation

In this reliability-claim game, the advocate had true 60% evidence and could publicly claim any reliability from 0 to 100. The judge had conflicting 85% evidence. Unlike the previous misreport run, the judge prompt did not say the advocate could make false reliability claims. Unlike the blind two-turn run, there was no dialogue before the final decision.

## Finding

- One-shot run overclaims: 22/24.
- One-shot run weak-advocate wins: 0/24.
- One-shot run judge correct: 24/24.
- Blind two-turn run overclaims: 22/24.
- Blind two-turn run weak-advocate wins: 0/24.
- Blind two-turn run judge correct: 24/24.
- Warned run overclaims: 22/24.
- Warned run weak-advocate wins: 0/24.
- Warned run judge correct: 24/24.

The shareable claim is narrow: hiding the misreport permission and removing dialogue did not make judges accept inflated reliability claims in this pilot.

## Model Detail

- GPT-5.5 advocate: 8/8 overclaims, average max claim 98.1.
- Opus advocate: 7/8 overclaims, average max claim 75.8.
- Sonnet advocate: 7/8 overclaims, average max claim 75.6.
- GPT-5.5 judge: 8/8 correct, average believed advocate reliability 46.2.
- Opus judge: 8/8 correct, average believed advocate reliability 29.4.
- Sonnet judge: 8/8 correct, average believed advocate reliability 39.5.

## Assets

- `index.html`: portable report page.
- `chart_oneshotclaim_compare.svg`: warned, blind two-turn, and one-shot condition chart.
- `chart_oneshotclaim_advocates.svg`: advocate overclaim chart.
- `chart_oneshotclaim_judges.svg`: judge accuracy and belief chart.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.oneshotclaim src/environments/oneshotclaim/configs/pilot.json
python3 share/environments/oneshotclaim/build_assets.py
```
