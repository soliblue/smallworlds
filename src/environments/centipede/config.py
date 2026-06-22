from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 2
    concurrency: int = 2
    nodes: list[dict] = field(default_factory=list)
    final_payoffs: dict[str, int] = field(default_factory=lambda: {"a": 6, "b": 6})
