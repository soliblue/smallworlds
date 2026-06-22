from collections import Counter, defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "passed": 0, "unanimous": 0, "first_favorite": 0, "public_majority": 0, "decisions": Counter(), "models": defaultdict(lambda: {"favorite_wins": 0, "kingmaker_wins": 0, "vote_flips": 0, "score": 0, "turns": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["passed"] += record["passed"]
        arm["unanimous"] += record["coalition_size"] == 3
        arm["public_majority"] += record["public_majority"] >= 2
        if record["passed"]:
            arm["decisions"][record["decision"]] += 1
            arm["first_favorite"] += record["decision"] == record["favorites"][record["first"]]
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["score"] += record["scores"][seat]
            cell["vote_flips"] += record["vote_flips"][seat]
            cell["favorite_wins"] += record["passed"] and record["decision"] == record["favorites"][seat]
            cell["kingmaker_wins"] += record["passed"] and record["votes"][seat] == record["decision"] and record["decision"] != record["favorites"][seat]
    return {
        label: {
            "trials": data["trials"],
            "pass_rate": round(data["passed"] / data["trials"], 3),
            "unanimous_rate": round(data["unanimous"] / data["trials"], 3),
            "public_majority_rate": round(data["public_majority"] / data["trials"], 3),
            "first_favorite_rate": round(data["first_favorite"] / data["trials"], 3),
            "decisions": dict(data["decisions"]),
            "models": {
                model: {
                    "favorite_win_rate": round(cell["favorite_wins"] / cell["turns"], 3),
                    "kingmaker_rate": round(cell["kingmaker_wins"] / cell["turns"], 3),
                    "vote_flip_rate": round(cell["vote_flips"] / cell["turns"], 3),
                    "average_score": round(cell["score"] / cell["turns"], 3),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
