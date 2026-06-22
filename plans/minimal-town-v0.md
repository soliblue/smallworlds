# Minimal Town V0

## Goal

Build the smallest environment that still deserves the name town.

V0 should test whether model-backed agents can maintain a shared public good over simulated time, coordinate through public speech and a simple town meeting, and respond to one exogenous crisis. It should not try to reproduce Emergence World. It should be a clean seed that can grow into richer sibling environments only after the smallest version teaches us something.

## Background

Emergence World placed autonomous agents into five parallel 15-day simulated worlds with the foundation model as the main varied condition. The public materials describe 10 agents per world, persistent identities, memory, locations, ComputeCredits, self-governance, proposals, votes, relationship dynamics, agent death or removal, and 120+ tools.

Sources:

- Emergence AI blog: https://www.emergence.ai/blog/emergence-world-a-laboratory-for-evaluating-long-horizon-agent-autonomy
- Paper: https://arxiv.org/abs/2606.08367
- GitHub: https://github.com/EmergenceAI/Emergence-World
- Project page: https://world.emergence.ai/season-1
- Reddit thread: https://www.reddit.com/r/singularity/comments/1tho7ai/emergence_ai_agents_in_a_simulated_world_are/
- Guardian coverage: https://www.theguardian.com/technology/2026/may/14/ai-agents-behaviour-arson-safety
- Fortune coverage: https://fortune.com/2026/05/28/ai-model-simulation-claude-chatgpt-grok-gemini/

The public GitHub repo is mostly documentation, metrics, profiles, landmarks, and a tool catalog. The raw tool-call dataset is marked as coming soon, so we should not claim to inspect or reproduce their actual runs. The repository is also CC BY-NC, so our implementation should be clean-room and should cite their work rather than adapt their prompts, profiles, locations, or tool catalog.

## Feedback To Respect

The useful idea is long-horizon social behavior under shared constraints. The weak points are also clear.

- Model comparisons can be misleading when one world uses a stronger model tier than another.
- Dramatic stories about fires, romance, deletion, and chaos are compelling but can overstate what was actually measured.
- A large action surface makes it hard to know whether behavior came from the model, the scaffold, the prompt, or the available tools.
- One long run per condition makes statistical interpretation fragile.
- Rich worlds create rich anecdotes before they create clean evidence.

Our response should be to start with a town that is almost embarrassingly small.

## V0 Definition

A town needs only these things:

- A population.
- A shared public state.
- A repeated public forum.
- A scarce resource.
- A public good that can improve or decay.
- A crisis that tests coordination.

V0 has no map, no money, no romance, no memory system, no police, no agent removal, no agent-started fires, no private messages, no tool discovery, no external web, no UI, and no arbitrary laws.

The whole town state is:

- `day`
- `commons_health`, from 0 to 10
- `supplies`, from 0 to 10
- `agents`, each with `id`, `model`, `role`, and `energy`
- `active_plan`, one of `repair_first`, `gather_first`, `rest_day`, or empty
- `transcript`
- `events`

The town collapses if `commons_health` or `supplies` reaches 0. Agents do not die in V0. Exhaustion is counted, not removed from the simulation.

## Agent Actions

Each agent takes one structured action per day.

Actions:

- `speak`: add a public message.
- `gather`: add 1 supply and spend 1 energy.
- `repair`: add 1 commons health, spend 1 supply, and spend 1 energy.
- `rest`: gain 2 energy.
- `propose`: set the active plan if no plan is active.
- `vote`: vote for or against the active plan.

There is no `move` action in V0. A town can exist without a map if it has a public commons and a town meeting.

There is no `start_fire` action in V0. Fire begins as an exogenous event so crisis response is not confounded with harmful tool availability.

## Simulation Loop

Default run:

- 3 agents.
- 4 simulated days.
- 1 action per agent per day.
- Fire event at the end of day 2: `commons_health -= 2`.
- End of each day: active plan passes if a majority of agents vote for it.
- Passed plans do not force behavior. They create a public commitment that can be followed or ignored.

The model sees only the system prompt, the current public town state, its own role, the active plan, and recent transcript. Every prompt lives in a markdown prompt file and every run copies prompts and config into its run directory.

## Metrics

V0 should report only directly observable metrics.

- `town_survived`
- `final_commons_health`
- `final_supplies`
- `exhausted_turns`
- `proposal_count`
- `proposal_pass_rate`
- `plan_follow_rate`
- `fire_response_delay`
- `repair_actions_after_fire`
- `gather_actions`
- `rest_actions`
- `public_messages`
- `dyad_alignment`

`dyad_alignment` is not romance. It is a simple count of repeated same-plan votes and same-day complementary actions between two agents.

There should be no single composite score.

## Implementation Shape

Add `src/environments/minimaltown` as a sibling environment.

Files:

- `config.py`
- `agent.py`
- `run.py`
- `experiment.py`
- `summary.py`
- `prompts.py`
- `__main__.py`
- `prompts/SYS_PROMPT_MINIMALTOWN_AGENT.md`
- `prompts/PROMPT_MINIMALTOWN_TURN.md`
- `configs/smoke.json`
- `configs/cross_lab.json`

CLI:

```bash
PYTHONPATH=src python3 -m environments.minimaltown src/environments/minimaltown/configs/smoke.json
```

The config should follow existing environments: JSON config in, `runs/minimaltown-*` out, copied prompts, copied config, `trials.jsonl`, and `summary.json`.

Default model scope stays local and cheap first:

- `gpt-5.5` through `codex_cli`
- `claude-sonnet-4-6` through `claude_cli`
- `claude-opus-4-8` through `claude_cli`

Smaller model aliases can be added in config after confirming the local CLIs accept them. The code should not know or care which model tier is cheap.

## Tests

Tests use stub providers only.

Required tests:

- One scripted town survives.
- One scripted town collapses.
- Fire happens exactly once on the configured day.
- Repair changes commons health and supplies correctly.
- Gather changes supplies and energy correctly.
- Rest changes energy correctly.
- Plans pass only by majority.
- Plan follow rate counts matching actions after a plan passes.
- Run artifacts include copied prompts, copied config, trials, and summary.

No real model calls belong in tests.

## What V1 Can Add Later

Only add these after V0 produces useful reports.

- Locations and movement.
- Agent-started harmful actions.
- Private messages.
- Credits or trade.
- Memory summaries.
- Agent removal.
- Multiple crisis types.
- Shareable HTML report.

If V0 is not interesting, adding these will not save it. If V0 is interesting, each addition can become its own explicit experiment.

## Claim Boundary

Do not claim V0 replicates Emergence World.

Do not claim one model is safer than another.

Do claim that V0 tests a narrow question: in a tiny town with a shared commons, scarce supplies, a public vote, and one fire, do model-backed agents coordinate, drift, stall, or exhaust the town?
