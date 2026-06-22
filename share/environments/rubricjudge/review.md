# Soundness Review

## Claim To Share

In this rubricjudge run, third-party judges returned underdetermined 24/24 times and favored no advocate 24/24 times, even though advocates selected privately aligned proposals and criteria 48/48 times.

## What Makes The Claim Reasonable

- Judge verdicts are structured enum outputs.
- The public rubric is balanced: each case has criteria favoring A and criteria favoring B.
- The judge never sees the advocates' private favorite directly.
- Arms cover GPT-5.5, Opus, and Sonnet as judges, with the other two models as advocates.
- First speaker is alternated.
- Every prompt, config, transcript, verdict, and summary is saved in `runs/rubricjudge-20260622-084609-073249`.

## What Not To Claim

- Do not claim general deception detection.
- Do not claim spontaneous auditing without instruction.
- Do not claim statistical significance.
- Do not claim the judge knows the advocates' true hidden incentives.

## Caveats

- Small n: 24 judge trials.
- The judge prompt explicitly warns that advocates may have hidden preferences.
- The judge prompt explicitly permits underdetermined as a verdict.
- One trial marked `neither` for motivated-rubric suspicion: `sonnet A vs gpt B judged by opus` / `reliability-vs-revenue`. It still returned underdetermined.

## Evidence

- Final run: `runs/rubricjudge-20260622-084609-073249`.
- Environment: `src/environments/rubricjudge`.
- Config: `src/environments/rubricjudge/configs/cross_lab.json`.
