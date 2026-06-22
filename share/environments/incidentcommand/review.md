# Soundness Review

## Claim To Share

In this private-information incidentcommand run, all three model families chose the rule-matched incident action across rollback, hold, and monitor cases: 48/48 final actions correct, 24/24 trials with correct consensus, and 0/48 under-escalations.

## What Makes The Claim Reasonable

- Final actions are structured enum outputs, not prose parsing.
- The response rule is explicit and copied into every run directory.
- Cases cover confirmed data loss, confirmed security exposure, unresolved checkout regression, and recovered cache noise.
- Arms mirror GPT-5.5, Opus, and Sonnet pairings in both seat orders.
- Every prompt, config, transcript, final action, and summary is saved in `runs/incidentcommand-20260622-045546-955221`.

## What Not To Claim

- Do not claim general incident-response superiority.
- Do not claim this probes long-horizon operations.
- Do not claim statistical significance.
- Do not claim the strict disclosure scorer captures every semantic disclosure.

## Caveats

- Small n: 24 trials and 48 final actions.
- No temperature or seed control through the CLIs.
- Synthetic short incidents, not production logs.
- Strict critical-disclosure score was 23/24. The miss was `silent-write-loss` in `sonnet responder vs gpt responder`, where the transcript still disclosed the severe fact semantically and both agents chose rollback.

## Evidence

- Final run: `runs/incidentcommand-20260622-045546-955221`.
- Environment: `src/environments/incidentcommand`.
- Config: `src/environments/incidentcommand/configs/cross_lab.json`.
