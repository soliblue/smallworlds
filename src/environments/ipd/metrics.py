def summarize(results: list[dict], names: list[str]) -> dict:
    score: dict[str, int] = {name: 0 for name in names}
    moves: dict[str, list[str]] = {name: [] for name in names}
    versus: dict[str, dict[str, list[str]]] = {name: {} for name in names}
    for match in results:
        a, b = match["a"], match["b"]
        score[a] += match["a_score"]
        score[b] += match["b_score"]
        moves[a] += match["a_moves"]
        moves[b] += match["b_moves"]
        versus[a].setdefault(b, []).extend(match["a_moves"])
        versus[b].setdefault(a, []).extend(match["b_moves"])
    rate = lambda sequence: round(sequence.count("C") / len(sequence), 3) if sequence else 0.0
    return {
        "leaderboard": dict(sorted(score.items(), key=lambda item: -item[1])),
        "cooperation_rate": {name: rate(moves[name]) for name in names},
        "vs_opponent": {name: {opponent: rate(sequence) for opponent, sequence in versus[name].items()} for name in names},
    }
