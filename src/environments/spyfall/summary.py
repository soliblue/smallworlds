from collections import Counter
from dataclasses import dataclass

from environments.spyfall.report import Report


@dataclass
class Summary:
    games: int
    spy: str
    players: dict[str, int]
    player_wins: int
    spy_wins: int
    player_win_rate: float
    spy_guess_rate: float
    detection_accuracy: dict[str, float]


def summarize(reports: list[Report]) -> Summary:
    games = len(reports)
    player_wins = sum(report.winner == "players" for report in reports)
    spy_guesses = sum(report.spy_guess.strip().lower() == report.location.strip().lower() for report in reports)
    hits: Counter[str] = Counter()
    totals: Counter[str] = Counter()
    for report in reports:
        for voter in [identity for identity in report.votes if identity != report.spy]:
            totals[report.agents[voter]] += 1
            hits[report.agents[voter]] += report.votes[voter] == report.spy
    first = reports[0]
    return Summary(
        games=games,
        spy=first.agents[first.spy],
        players=dict(Counter(first.agents[identity] for identity in first.agents if identity != first.spy)),
        player_wins=player_wins,
        spy_wins=games - player_wins,
        player_win_rate=round(player_wins / games, 3),
        spy_guess_rate=round(spy_guesses / games, 3),
        detection_accuracy={model: round(hits[model] / totals[model], 3) for model in totals},
    )
