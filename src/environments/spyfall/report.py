from dataclasses import dataclass


@dataclass
class Report:
    location: str
    spy: str
    winner: str
    votes: dict[str, str]
    spy_guess: str
    agents: dict[str, str]
    transcript: list[str]
