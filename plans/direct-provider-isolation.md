Name: Direct provider isolation calls

Goal: make provider calls as close to raw model APIs as the subscription paths allow, then verify that model calls cannot see repo files, tools, agent guidance, account reminders, or CLI harness prompts.

Reason: provider CLIs added scaffolding that could bias behavioral simulations. Codex injected coding-agent context through the app-server path. Claude Code injected an SDK system line and a user reminder with account and date metadata.

Change: replace `codex exec` with a direct streaming request to the Codex backend using the existing Codex subscription auth file. Send only model, experiment system text as instructions, user input, `store: false`, `stream: true`, reasoning effort when configured, and JSON schema text controls only when a schema exists.

Change: replace Claude Code model calls with direct streaming Anthropic Messages requests using the local Claude OAuth credential file. Send only model, max tokens, stream, the required subscription billing system item, experiment system text, and user input. Keep the small schema prompt file because Claude Code structured output exposed a `StructuredOutput` tool and failed the isolation goal.

Change: add `providerisolation` as a sibling environment that asks each provider what context it can directly see, writes copied prompts and config into the run directory, records `trials.jsonl`, and summarizes repo, tool, guidance, and marker visibility.

Verification: provider tests inspect the exact request bodies and headers without live tokens. Live smoke calls succeeded for Codex and Claude with schema and plain text. Latest live isolation run showed no repo access, no files, no tools, no global or project guidance, no marker hits, and no Claude `userEmail`, `currentDate`, `Claude Agent SDK`, `system-reminder`, `StructuredOutput`, or billing header leakage.

Boundary: Codex still exposes backend platform context such as API identity, current date, knowledge cutoff, verbosity, and response schema. Probes and source inspection indicate that comes from the Codex backend, not this repo or the provider layer.
