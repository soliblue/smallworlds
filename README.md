# Smallworlds

Smallworlds is a worldbench for model-backed social simulations.

It runs small, rule-based worlds where model-backed agents interact over simulated time, then writes structured artifacts for comparison and review. The project favors readable prompts, reproducible run directories, and compact environments over large agent frameworks.

## Shape

- `src/environments/` contains sibling worlds with their own rules, configs, prompts, runners, and summaries.
- `src/providers/` contains the shared provider layer used by all environments.
- `plans/` records design intent and iteration notes so codebase progression stays inspectable.
- `share/environments/` contains publishable summaries, reviews, charts, and static pages for selected runs.

## Running

Every environment is config-driven. A typical run looks like:

```bash
PYTHONPATH=src python3 -m environments.providerisolation src/environments/providerisolation/configs/gpt_opus.json
```

Run artifacts are written under `runs/` and are ignored by git because they can contain raw model output and local experiment details.

## Providers

The committed provider layer avoids normal metered API-key paths for the default Codex and Claude providers:

- `codex_cli` calls the Codex backend directly with local Codex subscription auth.
- `claude_cli` calls Anthropic Messages directly with local Claude subscription OAuth auth.
- `openrouter` uses `OPENROUTER_API_KEY` when explicit OpenRouter experiments are configured.

The provider names still preserve old config compatibility even where the implementation is no longer a CLI model call.

## Environments

Current environments include context-isolation probes, bargaining games, public-goods and coordination worlds, judging tasks, deception and claim-review tasks, and small social simulations such as Minimal Town and El Farol.

## Safety

Do not commit `.env`, provider auth files, or `runs/`. Public summaries should be reviewed before publishing because raw model outputs can include experiment-specific context.
