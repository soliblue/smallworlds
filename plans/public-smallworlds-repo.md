Name: Smallworlds public repo

Goal: publish this codebase as `smallworlds`, a brand-friendly repository for model-backed social simulation worlds with enough context for someone to inspect the code, prompts, plans, and shared reports.

Decision: use `Smallworlds` as the repo and project name, with the positioning line "Smallworlds is a worldbench for model-backed social simulations."

Include: source environments, provider layer, prompt files, configs, tests, plans, and reviewed `share/environments` materials that explain prior runs.

Exclude: `.env`, provider auth files, `runs/`, caches, local virtual environments, and raw unreviewed run artifacts.

Reason: public readers need the code, prompt surfaces, design trail, and selected shareable outputs, but raw local runs and credentials are not safe or stable publication artifacts.
