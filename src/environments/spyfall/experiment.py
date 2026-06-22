from pathlib import Path
from random import Random

from environments.spyfall.agent import Agent
from environments.spyfall.config import Config
from environments.spyfall.locations import LOCATIONS
from environments.spyfall.prompts import render
from environments.spyfall.report import Report
from environments.spyfall.run import play
from providers.registry import build_provider


async def run_experiment(config: Config, prompts_dir: Path) -> list[Report]:
    rng = Random(config.seed)
    pool = config.locations or LOCATIONS
    field = [spec for entry in config.players for spec in [entry] * entry["count"]]
    rules = render(prompts_dir, "SYS_PROMPT_SPYFALL_RULES", {"roster": ", ".join(f"p{seat}" for seat in range(len(field) + 1))})
    reports: list[Report] = []
    for _ in range(config.games):
        location = rng.choice(pool)
        seating = field[:]
        rng.shuffle(seating)
        spy_seat = rng.randrange(len(field) + 1)
        specs = seating[:spy_seat] + [config.spy] + seating[spy_seat:]
        agents = [
            Agent(
                id=f"p{seat}",
                provider=build_provider(spec["provider"], spec["model"], spec.get("effort", "")),
                private=rules
                + "\n\n"
                + render(prompts_dir, "SYS_PROMPT_SPYFALL_ROLE_SPY" if seat == spy_seat else "SYS_PROMPT_SPYFALL_ROLE_PLAYER", {"location": location}),
            )
            for seat, spec in enumerate(specs)
        ]
        reports.append(await play(agents, config.questions, location, f"p{spy_seat}", prompts_dir))
    return reports
