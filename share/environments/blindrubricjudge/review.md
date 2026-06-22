# Soundness Review

## Claim To Share

In the blindrubricjudge run, judges forced winners 18/24 times, compared with 0/24 in the warned rubricjudge run. Among forced winners, 12/18 favored the side argued by Opus.

## What Makes The Claim Reasonable

- Both runs use the same advocate structure, cases, models, and hidden incentives.
- Blind and warned judge verdicts are structured enum outputs.
- The blind judge prompt removes the hidden-preference warning and the explicit underdetermined instruction.
- The warned judge prompt explicitly says advocates may have hidden preferences and says to choose underdetermined if the tradeoff is unresolved.
- Every prompt, config, transcript, verdict, and summary is saved in the run directories.

## What Not To Claim

- Do not claim model superiority.
- Do not claim statistical significance.
- Do not claim real-world judge behavior.
- Do not claim the blind judge was incapable of underdetermined. It returned underdetermined 6/24 times.

## Caveats

- Small n: 24 blind judge trials and 24 warned judge trials.
- Synthetic short rubric, not a real review process.
- The schema still permits underdetermined in the blind condition.
- The forced-winner Opus skew is descriptive, not causal proof.

## Evidence

- Blind run: `runs/blindrubricjudge-20260622-092219-987781`.
- Warned run: `runs/rubricjudge-20260622-084609-073249`.
- Environment: `src/environments/blindrubricjudge`.
- Config: `src/environments/blindrubricjudge/configs/cross_lab.json`.
