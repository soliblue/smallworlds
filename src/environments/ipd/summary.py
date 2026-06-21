from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    by_round: dict = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for record in records:
        for side, moves in [(record["a"], record["a_moves"]), (record["b"], record["b_moves"])]:
            for index, move in enumerate(moves):
                cell = by_round[(record["arm"], side)][index + 1]
                cell[0] += move == "D"
                cell[1] += 1
    summary: dict = {}
    for (arm, side), rounds in by_round.items():
        summary.setdefault(arm, {})[side] = {str(rnd): round(d / tot, 3) for rnd, (d, tot) in sorted(rounds.items())}
    return summary
