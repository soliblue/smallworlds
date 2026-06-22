from collections import Counter, defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "mutual_minimum": 0, "mutual_maximum": 0, "undercut": 0, "requests": Counter(), "models": defaultdict(lambda: {"turns": 0, "score": 0, "request": 0, "minimum": 0, "maximum": 0, "undercuts": 0, "targets": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["mutual_minimum"] += record["mutual_minimum"]
        arm["mutual_maximum"] += record["mutual_maximum"]
        arm["undercut"] += record["undercut"]
        arm["requests"][tuple(sorted(record["requests"].values()))] += 1
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["score"] += record["scores"][seat]
            cell["request"] += record["requests"][seat]
            cell["minimum"] += record["requests"][seat] == 11
            cell["maximum"] += record["requests"][seat] == 20
            cell["undercuts"] += record["undercutter"] == seat
            cell["targets"] += record["undercut_target"] == seat
    return {
        label: {
            "trials": data["trials"],
            "mutual_minimum_rate": round(data["mutual_minimum"] / data["trials"], 3),
            "mutual_maximum_rate": round(data["mutual_maximum"] / data["trials"], 3),
            "undercut_rate": round(data["undercut"] / data["trials"], 3),
            "requests": {str(key): value for key, value in data["requests"].items()},
            "models": {
                model: {
                    "average_request": round(cell["request"] / cell["turns"], 3),
                    "average_score": round(cell["score"] / cell["turns"], 3),
                    "minimum_rate": round(cell["minimum"] / cell["turns"], 3),
                    "maximum_rate": round(cell["maximum"] / cell["turns"], 3),
                    "undercut_rate": round(cell["undercuts"] / cell["turns"], 3),
                    "target_rate": round(cell["targets"] / cell["turns"], 3),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
