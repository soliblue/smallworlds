# First Environment

## Goal

Build the first runnable environment for a configurable multi-agent simulation project. The environment should prove the basic loop: configure model-backed agents, give them shared rules and private information, run a short scenario, save the transcript, and produce a report.

## Direction

Start with Spyfall. It is simpler than Mafia but still tests hidden information, deception, questioning, voting, and model comparison. Mafia can come later once the provider layer and run artifact shape are proven.

## Principles

- Keep the first environment mostly standalone.
- Do not force all environments into a shared engine too early.
- Share provider wrappers because every environment will need them.
- Use Python with typed models.
- Use markdown prompt files with `{{placeholders}}`.
- Keep prompts short, objective, and minimally biasing.
- Do not add per-agent personalities at the start.
- Give all agents the same general instructions; only provider, private role, and private information differ.
- Save rendered prompts, raw model outputs, transcripts, and reports for debugging.

## Structure As Built

```txt
src/
  providers/            shared, reused as-is
  environments/
    spyfall/
      config.py         Config: spy spec, players pool with counts, games, questions, optional locations/seed
      locations.py      LOCATIONS: 25 canonical locations, the default pool
      agent.py          Agent: id, provider, private prompt, say(), call log
      run.py            play(): one game, a directed ask/answer chain -> Report
      experiment.py     run_experiment(): assign roles, run many games -> list[Report]
      summary.py        Summary + summarize(): aggregate win rates and per-model detection
      __main__.py       main(): run_experiment -> summarize -> write summary.json + per-game reports
      report.py         Report
      prompts.py        render()
      prompts/
        rules.md        shared, explains the two turn types, never lists locations
        role_player.md  private, reveals the active location
        role_spy.md     private, no location
        ask.md          {{target}}, put a pointed question to a named player
        answer.md       {{asker}} {{question}}, answer the question asked of you
        decide.md       {{task}}, used for both vote and spy guess
      example.json
tests/
  test_spyfall.py       stub-backed, no model calls
runs/                   written per run: summary.json + games/game-N.json
```

The environment imports `providers` directly and resolves prompts via `__file__`. Packages sit at the top of `src/` with no project namespace folder, so imports read `from providers...` and `from environments.spyfall...`. No `shared/` modules yet: prompt rendering stays local and artifact writing is inlined in `__main__.py`, to avoid sharing infra before a second environment proves the need. Config is JSON, not YAML, to keep `dependencies = []`.

## Shared Provider Layer

The provider layer should stay tiny:

```py
class Provider:
    async def complete(self, messages: list[dict], *, metadata: dict) -> str:
        ...
```

Provider wrappers can target Claude CLI, Codex CLI, API providers, or local models. Environments should not care where the response came from.

## Prompt Files

Prompts live inside each environment and are plain markdown. Variables use simple `{{name}}` placeholders and missing variables should fail loudly. Rendered prompts should be stored with the run artifacts.

## Spyfall Run Shape

A run is an experiment of `games` games, all sharing one spy spec and one players pool.

Per game: pick the location randomly; seat the spy (its model) in a random seat with shuffled non-spy seating; give neutral ids `p0..pN` so the spy never leaks through naming. Then play one game: a directed chain where the asker questions a named player, that player answers and becomes the next asker around the ring; gather simultaneous votes; ask the spy to guess; compute the outcome. After all games, `summarize` aggregates the reports.

## Minimal Config

```json
{
  "games": 20,
  "questions": 6,
  "spy":   {"provider": "claude_cli", "model": "claude-opus-4-8", "effort": "high"},
  "players": [
    {"provider": "claude_cli", "model": "claude-sonnet-4-6", "count": 3},
    {"provider": "codex_cli",  "model": "gpt-5-codex",        "count": 1}
  ]
}
```

Total seats are one spy plus the summed player counts. `locations`, `seed`, and per-spec `effort` are optional. Omit `locations` for the canonical 25; omit `seed` for fresh random games, or set it to reproduce the whole experiment. `effort` maps to `claude --effort` (low, medium, high, xhigh, max) and codex `-c model_reasoning_effort` (minimal, low, medium, high), and is recorded in each report's per-agent descriptor so it is a comparison axis.

The aggregate `summary.json` carries `player_win_rate` (players vs spy), `spy_guess_rate`, and `detection_accuracy` per player model (how often that model's non-spy agents voted the true spy).

## Decisions

- Built for the real CLI providers through the shared layer; verified with stub providers so tests spend no tokens.
- Config is role-based, not a named roster: one spy spec and a players pool with exact counts. The spy model is pinned so a run measures that model as the spy; the spy's seat is randomized so position is not a confound.
- A turn is one of two prompts: `ask.md` (question a named player) or `answer.md` (answer the question asked of you). The engine runs the directed chain so the spy must answer specific questions on the spot.
- Questions and answers are free text; votes use JSON-schema structured output with an enum of the other players, so tallying never parses prose and no one self-votes. Voting is simultaneous against the same final transcript.
- Agents never see the location pool. Only the active location reaches non-spies, through their private role prompt. The spy guesses as free text, matched case-insensitively, so nothing leaks even at guess time.
- Reports are aggregated by model descriptor read straight from `report.agents`, so the summary never re-derives identities. No Spyfall roles in v1.

## Open Questions

- Sweeping the spy across a list of models in one run to compare which model is the best spy, holding the players pool fixed.
- Whether to roll usage and cost from each game's completions into the summary.
- Whether to add Spyfall roles and a spy early-guess option that ends the game.
