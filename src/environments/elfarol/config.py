from dataclasses import dataclass, field


@dataclass
class Config:
    arms: list[dict]
    models: dict[str, dict[str, str]] = field(default_factory=dict)
    repeats: int = 1
    concurrency: int = 1
    weeks: int = 5
    capacity: int = 3
    attend_reward: int = 2
    crowd_penalty: int = -1
    stay_reward: int = 0
