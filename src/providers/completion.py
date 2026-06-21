from dataclasses import dataclass, field


@dataclass
class Completion:
    text: str
    provider: str
    model: str
    duration_ms: float
    data: dict = field(default_factory=dict)
    usage: dict = field(default_factory=dict)
    cost_usd: float = 0.0
    raw: dict = field(default_factory=dict)
