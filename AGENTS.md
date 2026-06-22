# Goal

Build a configurable multi-agent world simulator where model-backed agents interact inside rule-based environments, run over simulated time, and produce structured reports comparing behavior and outcomes.

# On Work

Context rot destroys intelligence, so every word in AGENTS.md, skills, or sub-agent definitions should be load-bearing for future decisions; prefer deleting over adding. Whenever possible, delegate to sub-agents so the root session acts as an orchestrator to preserve context as much as possible.

Simplicity matters most: a five-stage workflow has five failure points, and that cost compounds quickly. The first solution or wording is rarely best; iterate toward the simplest concise version, even when it loses edge cases.

For meaningful codebase changes, add or update a concise document in `plans/` so the progression of the system stays readable.

# On Cost

To save money, agents run through the Claude and Codex CLIs covered by existing Claude Max and Codex Pro subscriptions, so first explorations are limited to models reachable through these providers.

# On Environments

Each environment keeps its own logic and prompts and shares only the provider layer; a variation can be a sibling environment rather than a hack inside an existing one. Experiments are config files over an environment, never standalone scripts, and every prompt a model sees lives in a readable file named for the message it becomes, SYS_PROMPT_* for the system prompt and PROMPT_* for the user turn, never inlined in code. Every run writes the exact prompts and config it used into its own directory, so a run you cannot reconstruct from its own artifacts alone is a bug.

# On Coding

Prefer deleting over adding; if it isn't load-bearing, remove it. Write no comments, no docstrings, and no headers, and avoid em dashes everywhere, including code, commits, and generated text. Type every argument and return value, keep imports explicit with no wildcards, and put one class per file so that a filename is a promise about what is inside and placing a file stays mechanical.

Structure code around the happy path, doing the work with positive conditionals rather than early returns or failure-first guards, and let errors propagate without try/except unless it is explicitly requested. Reach for a ternary on simple conditionals and default parameters over None checks. Avoid single-use variables or functions by inlining the expression, and confirm before extracting any helper.
