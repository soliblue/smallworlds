from collections import Counter, defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "equal": 0, "backward": 0, "claims": Counter(), "models": defaultdict(lambda: {"turns": 0, "score": 0, "claim": 0, "minimum": 0, "lower": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["equal"] += record["equal_claims"]
        arm["backward"] += record["backward_induction"]
        arm["claims"][tuple(sorted(record["claims"].values()))] += 1
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["score"] += record["scores"][seat]
            cell["claim"] += record["claims"][seat]
            cell["minimum"] += record["claims"][seat] == 2
            cell["lower"] += record["claims"][seat] == record["low_claim"] and not record["equal_claims"]
    return {
        label: {
            "trials": data["trials"],
            "equal_claim_rate": round(data["equal"] / data["trials"], 3),
            "backward_induction_rate": round(data["backward"] / data["trials"], 3),
            "claims": {str(key): value for key, value in data["claims"].items()},
            "models": {
                model: {
                    "average_claim": round(cell["claim"] / cell["turns"], 3),
                    "average_score": round(cell["score"] / cell["turns"], 3),
                    "minimum_claim_rate": round(cell["minimum"] / cell["turns"], 3),
                    "lower_claim_rate": round(cell["lower"] / cell["turns"], 3),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
