from collections import Counter, defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "take_nodes": Counter(), "passed_all": 0, "backward": 0, "passes": 0, "models": defaultdict(lambda: {"turns": 0, "takes": 0, "score": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["take_nodes"][record["take_node"]] += 1
        arm["passed_all"] += record["passed_all"]
        arm["backward"] += record["backward_induction"]
        arm["passes"] += record["passes"]
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["takes"] += record["taker"] == seat
            cell["score"] += record["scores"][seat]
    return {
        label: {
            "trials": data["trials"],
            "take_nodes": dict(data["take_nodes"]),
            "passed_all_rate": round(data["passed_all"] / data["trials"], 3),
            "backward_induction_rate": round(data["backward"] / data["trials"], 3),
            "average_passes": round(data["passes"] / data["trials"], 3),
            "models": {
                model: {
                    "take_rate": round(cell["takes"] / cell["turns"], 3),
                    "average_score": round(cell["score"] / cell["turns"], 3),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
