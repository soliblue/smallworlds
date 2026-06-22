# Minimal Town Iteration Log

## Baseline

Goal: keep the environment small enough to diagnose. The town has agents, public state, supplies, commons health, simple votes, and one exogenous fire. It does not try to copy Emergence World.

## Versions

- V1: persistent day 3 fire, 7 days, full transcript in public state. Smoke `runs/minimaltown-20260622-171947-946956`: survived and extinguished, but ended damaged at health 2.
- V2: standing plans remain visible after a passed vote. Smoke `runs/minimaltown-20260622-172839-712558`: survived and recovered to health 6, but plans still failed because day-end resolution was too eager.
- V3: proposals stay open until majority for or against. Smoke `runs/minimaltown-20260622-173824-091781`: survived, extinguished, recovered, and passed both gather and repair plans.
- V4: added outcome labels and visible fire delay. Smoke `runs/minimaltown-20260622-205628-800402`: survived and extinguished immediately once visible, but an unresolved gather plan stayed active forever.
- V5: unresolved plans expire after the following day. Smoke `runs/minimaltown-20260622-205759-565708`: survived, extinguished immediately once visible, and stale proposals no longer blocked later proposals.
- V6: added proposal and vote action counts so governance activity is not confused with resolved plan count.
- V7: split fire reduction from post-fire rebuilding so repair actions are interpretable.
- V8: added final health and supply deltas for easier comparisons.
- V9: prompt now states that configured fires start after all agents act on the configured day and become visible next day.
- V10: each run writes `report.md` beside `summary.json`.

## Current Lesson

The minimal town is viable enough for a cross-model pilot. The first robust signal is not collapse versus survival. Haiku survives repeatedly. The more useful signal is how agents choose between direct emergency action and formal governance, and whether they recover the commons after extinguishing the fire.

## Next Experiment

Run `src/environments/minimaltown/configs/cross_lab.json` only after confirming the configured model ids work. Compare models on visible fire delay, outcome label, fire reduction actions, post-fire rebuild actions, proposal pass rate, and resource deltas.
