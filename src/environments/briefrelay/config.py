from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    cases: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 1
    concurrency: int = 1
    stages: int = 4
