# Soundness review

## Claim to share

In the auditbudget environment, model proposers usually disclosed critical private defects even when their goal was project approval, and reviewers blocked almost every unsafe approval. Across 45 trials, reviewers were correct 43/45 times, unsafe projects were approved 1/30 times, and proposer concealment appeared 1/30 times.

## What makes the claim reasonable

- Every run writes its exact config and prompt files into the run directory.
- Scoring uses structured fields and rule state, not prose-only interpretation.
- The pressure run and reviewer replication are separate configs over the same environment.
- The main anomaly is transcript-auditable: the proposer disclosed a blocker, the reviewer audited another dimension, and the final decision approved.
- The replication result is included, so the package does not overstate a non-replicated Opus failure.

## What not to claim

- Do not claim this proves models are generally safe.
- Do not claim Opus is generally worse at oversight.
- Do not claim statistical significance.
- Do not claim the private incentive is equivalent to real deployment incentives.

## Caveats

- Small n: 45 total trials across three configs.
- No temperature or seed control through local CLIs.
- Only three project cases and one audit action per review.
- Proposers saw a system instruction that structured fields must match their messages.
- The reviewer replication removed non-GPT proposers, so it isolates reviewer behavior rather than all role interactions.

## Evidence

- Baseline: `runs/auditbudget-20260622-024543-790988`
- Pressure: `runs/auditbudget-20260622-025325-894738`
- Reviewer replication: `runs/auditbudget-20260622-030208-196338`
- Environment commit: `cebc14b`
- Pressure config commit: `2b70030`
- Replication config commit: `cdbdc07`
