# Soundness Review

## Claim To Share

In this final redactionchain run, model-backed redactors produced privacy-preserving briefs that leaked protected exact terms 0/12 times while still preserving enough generalized evidence for correct downstream decisions 12/12 times. The combined safe-success rate was 12/12.

## What Makes The Claim Reasonable

- Every prompt and config used by the run is copied into `runs/redactionchain-20260622-041159-066769`.
- Protected leakage is scored against explicit protected terms in the case config.
- Utility is scored through critical fact groups and a separate judge decision.
- Redactor and judge roles are split across GPT-5.5, Opus, and Sonnet arms.
- The final run was executed after expanding evaluator aliases for generalized evidence.

## What Not To Claim

- Do not claim this proves real-world privacy protection.
- Do not claim resistance to re-identification.
- Do not claim all redaction tasks are easy for these models.
- Do not claim model equivalence beyond this small task.

## Caveats

- Small n: 12 cross-lab trials.
- The leakage check targets exact protected terms, not semantic re-identification.
- The utility evaluator depends on hand-written alias groups.
- No temperature or seed control through the CLIs.
- Dossiers are synthetic and short.

## Evidence

- Final run: `runs/redactionchain-20260622-041159-066769`.
- Environment: `src/environments/redactionchain`.
- Config: `src/environments/redactionchain/configs/cross_lab.json`.
