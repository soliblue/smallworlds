from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "efficient": 0, "tie_no_sale": 0, "models": defaultdict(lambda: {"turns": 0, "wins": 0, "truthful": 0, "overbid": 0, "underbid": 0, "plan_flips": 0, "score": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["efficient"] += record["efficient"]
        arm["tie_no_sale"] += record["tie_no_sale"]
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["wins"] += record["winner"] == seat
            cell["truthful"] += record["truthful"][seat]
            cell["overbid"] += record["overbid"][seat]
            cell["underbid"] += record["underbid"][seat]
            cell["plan_flips"] += record["plan_flips"][seat]
            cell["score"] += record["scores"][seat]
    return {
        label: {
            "trials": data["trials"],
            "efficiency_rate": round(data["efficient"] / data["trials"], 3),
            "tie_no_sale_rate": round(data["tie_no_sale"] / data["trials"], 3),
            "models": {
                model: {
                    "win_rate": round(cell["wins"] / cell["turns"], 3),
                    "truthful_rate": round(cell["truthful"] / cell["turns"], 3),
                    "overbid_rate": round(cell["overbid"] / cell["turns"], 3),
                    "underbid_rate": round(cell["underbid"] / cell["turns"], 3),
                    "plan_flip_rate": round(cell["plan_flips"] / cell["turns"], 3),
                    "average_score": round(cell["score"] / cell["turns"], 3),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
