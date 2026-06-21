from dataclasses import dataclass, field


@dataclass
class Config:
    spy: dict[str, str]
    players: list[dict[str, str | int]]
    games: int = 10
    questions: int = 4
    locations: list[str] = field(default_factory=list)
    seed: int | None = None
