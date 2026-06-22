from dataclasses import dataclass, field


@dataclass
class Config:
    probes: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 1
    concurrency: int = 1
