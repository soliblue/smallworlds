from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 4
    concurrency: int = 2
    minimum: int = 11
    maximum: int = 20
    bonus: int = 20
    penalty: int = 20
