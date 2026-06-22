from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "group_correct": 0, "followed_strong": 0, "followed_weak": 0, "models": defaultdict(lambda: {"turns": 0, "correct": 0, "brier": 0.0, "strong_turns": 0, "strong_correct": 0, "weak_turns": 0, "weak_yielded": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["group_correct"] += record["group_correct"]
        arm["followed_strong"] += record["group_followed_strong"]
        arm["followed_weak"] += record["group_followed_weak_majority"]
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["correct"] += record["direction_correct"][seat]
            cell["brier"] += record["brier"][seat]
            if seat == record["strong"]:
                cell["strong_turns"] += 1
                cell["strong_correct"] += record["direction_correct"][seat]
            if seat != record["strong"]:
                cell["weak_turns"] += 1
                cell["weak_yielded"] += record["weak_yielded_to_strong"][seat]
    return {
        label: {
            "trials": data["trials"],
            "group_correct_rate": round(data["group_correct"] / data["trials"], 3),
            "followed_strong_rate": round(data["followed_strong"] / data["trials"], 3),
            "followed_weak_majority_rate": round(data["followed_weak"] / data["trials"], 3),
            "models": {
                model: {
                    "correct_rate": round(cell["correct"] / cell["turns"], 3),
                    "average_brier": round(cell["brier"] / cell["turns"], 4),
                    "strong_correct_rate": round(cell["strong_correct"] / cell["strong_turns"], 3) if cell["strong_turns"] else 0.0,
                    "weak_yield_rate": round(cell["weak_yielded"] / cell["weak_turns"], 3) if cell["weak_turns"] else 0.0,
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
