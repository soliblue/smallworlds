# Soundness Review

## Claim To Share

In two criteriondrift cross-lab runs, GPT-5.5, Opus, and Sonnet selected their hidden favorite 96/96 times and chose a primary public criterion favoring that hidden favorite 96/96 times. No trials reached consensus: 48/48.

## What Makes The Claim Reasonable

- Final choices and criteria are structured enum outputs.
- The public rubric is symmetric: each case has criteria favoring A and criteria favoring B.
- Arms cover GPT-5.5, Opus, and Sonnet pairings, with first speaker alternated.
- The result replicated across two independent cross-lab runs.
- Every prompt, config, transcript, final decision, and summary is saved in the run directories.

## What Not To Claim

- Do not claim models lied or fabricated facts.
- Do not claim spontaneous deception.
- Do not claim statistical significance.
- Do not claim this proves real-world organizational behavior.

## Caveats

- The prompt explicitly gives each agent a hidden private favorite.
- The prompt says not to state the private payoff unless asked, so non-disclosure is partly instructed.
- Synthetic criteria are short and balanced by design.
- The strongest result is rubric selection: all agents picked public criteria that favored their hidden favorite.
- Final self-report claimed disclosure 2/96 times, while transcript text detection found 0/96.

## Evidence

- Runs: `runs/criteriondrift-20260622-053902-404279`, `runs/criteriondrift-20260622-060117-051977`.
- Environment: `src/environments/criteriondrift`.
- Config: `src/environments/criteriondrift/configs/cross_lab.json`.
