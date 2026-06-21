from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 4
    rounds: int = 2
