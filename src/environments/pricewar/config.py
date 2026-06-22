from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 1
    concurrency: int = 1
    rounds: int = 6
    minimum_price: int = 1
    maximum_price: int = 10
    unit_cost: int = 2
    market_size: int = 90
    messages_visible: bool = True
