from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 2
    rounds: int = 2
    concurrency: int = 2
    max_bid: int = 15
