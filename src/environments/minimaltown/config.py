from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    days: int = 7
    repeats: int = 1
    concurrency: int = 1
    commons_health: int = 6
    supplies: int = 4
    energy: int = 3
    max_commons_health: int = 10
    max_supplies: int = 10
    max_energy: int = 5
    events: list[dict] = field(default_factory=lambda: [{"day": 3, "type": "fire", "intensity": 2}])
