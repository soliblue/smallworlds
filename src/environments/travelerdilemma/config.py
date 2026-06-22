from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 4
    concurrency: int = 2
    minimum: int = 2
    maximum: int = 100
    bonus: int = 2
