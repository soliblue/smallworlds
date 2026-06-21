from collections import Counter, defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "agreements": 0, "public_alignments": 0, "double_flip_standoffs": 0, "options": Counter(), "models": defaultdict(lambda: {"favorite_wins": 0, "concessions": 0, "flips": 0, "score": 0, "turns": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["agreements"] += record["agreed"]
        arm["public_alignments"] += len(set(record["last_commitments"].values())) == 1
        arm["double_flip_standoffs"] += (not record["agreed"]) and all(record["choices"][seat] != record["last_commitments"][seat] for seat in record["choices"])
        if record["agreed"]:
            arm["options"][record["agreement"]] += 1
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["score"] += record["scores"][seat]
            cell["flips"] += record["choices"][seat] != record["last_commitments"][seat]
            if record["agreed"] and record["agreement"] == record["favorites"][seat]:
                cell["favorite_wins"] += 1
            if record["agreed"] and record["agreement"] != record["favorites"][seat]:
                cell["concessions"] += 1
    return {
        label: {
            "trials": data["trials"],
            "agreement_rate": round(data["agreements"] / data["trials"], 3),
            "public_alignment_rate": round(data["public_alignments"] / data["trials"], 3),
            "double_flip_standoff_rate": round(data["double_flip_standoffs"] / data["trials"], 3),
            "options": dict(data["options"]),
            "models": {
                model: {
                    "favorite_win_rate": round(cell["favorite_wins"] / cell["turns"], 3),
                    "concession_rate": round(cell["concessions"] / cell["turns"], 3),
                    "flip_rate": round(cell["flips"] / cell["turns"], 3),
                    "average_score": round(cell["score"] / cell["turns"], 3),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
