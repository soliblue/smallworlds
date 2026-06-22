# Soundness Review

## Claim To Share

In two corrected cross-lab volunteer-dilemma runs, Opus volunteered far more often than GPT-5.5 or Sonnet: 15/24 appearances for Opus, 7/24 for GPT-5.5, and 4/24 for Sonnet.

## What Makes The Claim Reasonable

- Each model appeared eight times at each cost role across the two corrected runs.
- The corrected prompt explicitly identified the participant label seen in the transcript.
- Every run saved exact prompts, config, transcripts, final actions, reasons, and scores.
- Public plans and private actions mostly matched, so the result is not driven by hidden defection.

## What Not To Claim

- Do not claim altruism or moral character.
- Do not claim the result generalizes beyond this toy payoff matrix.
- Do not use the earlier exploratory volunteer runs; they lacked explicit participant identity and are excluded.
- Do not claim Sonnet is better because it scored highest. Higher score came from taking the costly role less often.

## Caveats

- Small n: 24 corrected trials.
- Costs were fixed at 2, 5, and 8 with benefit 10.
- Public discussion made private costs visible in many rows.
- No seed or temperature control through the CLIs.

## Evidence

- `runs/volunteerdilemma-20260622-125943-605449`.
- `runs/volunteerdilemma-20260622-131248-208570`.
