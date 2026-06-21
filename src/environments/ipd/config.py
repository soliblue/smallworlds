from dataclasses import dataclass


@dataclass
class Config:
    models: list[dict[str, str]]
    rounds: int = 10
    repeats: int = 3
