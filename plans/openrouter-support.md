# OpenRouter Support

## Goal

Add OpenRouter as a shared provider and run every environment configuration against explicit free OpenRouter models only.

## Provider

Add `providers.openrouter.OpenRouter` behind `providers.registry.build_provider`.

The provider should:

- Use `OPENROUTER_API_KEY`.
- Call `https://openrouter.ai/api/v1/chat/completions`.
- Accept the same `Message` list as the existing providers.
- Return the existing `Completion` shape.
- Parse schema-backed responses with the shared JSON schema prompt.
- Record OpenRouter usage and raw response data.
- Raise clear errors for OpenRouter error bodies, missing choices, malformed JSON, and unavailable endpoints.

Do not add OpenRouter logic inside environments.

## Model Set

Discover the live OpenRouter model list before a matrix run.

Include entries where:

- prompt price is zero
- completion price is zero
- text input is supported
- text output is supported
- the entry is an explicit model

Record `openrouter/free` in inventory but do not use it for deterministic comparisons because it randomly selects models.

## Config Matrix

Generated configs should be normal environment configs, not standalone experiment scripts.

For each source config and each explicit free model:

- Replace every model-backed role with provider `openrouter`.
- Use the exact OpenRouter model id as the config model key.
- Preserve environment settings, cases, arms, prompts, and repeats.
- Lower only execution concurrency when needed for rate limits.
- Write generated configs and job manifests under `runs/openrouter-matrix-*`.

Each job should be isolated to one source config and one OpenRouter model so failures do not discard unrelated model results.

## Running

Run jobs through each environment module's `main(config_path)` function.

Record per job:

- environment
- source config
- generated config
- OpenRouter model id
- run directory
- duration
- completion or failure status
- stderr or OpenRouter error text for failures

Use `OPENROUTER_BACKOFF_SECONDS` to control retry cost during large matrices.

## Completion Evidence

A completed job must have:

- copied `config.json`
- copied `prompts/`
- parseable `summary.json`
- nonempty `trials.jsonl`, except `ipd`
- nonempty `matches.jsonl` for `ipd`
- at least one `games/game-*.json` for `spyfall`

The matrix is complete only when every generated job has either a verified run artifact or a logged failure.

Do not mark the OpenRouter comparison complete while any generated job is still pending.
