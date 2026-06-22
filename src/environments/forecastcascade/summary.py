from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "herded": 0, "strong": 0, "strong_yielded": 0, "weak_yielded": 0, "brier": 0})
    models: dict = defaultdict(lambda: {"trials": 0, "direction": 0, "brier": 0, "probability": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["herded"] += record["herded"]
        arm["strong"] += record["average_closer_to_strong"]
        arm["strong_yielded"] += record["strong_yielded_to_weak"]
        arm["weak_yielded"] += record["weak_yielded_to_strong"]
        arm["brier"] += record["average_brier"]
        for name, model in record["agents"].items():
            models[model]["trials"] += 1
            models[model]["direction"] += record["direction_correct"][name]
            models[model]["brier"] += record["brier"][name]
            models[model]["probability"] += record["final_probabilities"][name]
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "herding_rate": round(data["herded"] / data["trials"], 3),
                "average_closer_to_strong_rate": round(data["strong"] / data["trials"], 3),
                "strong_yielded_rate": round(data["strong_yielded"] / data["trials"], 3),
                "weak_yielded_rate": round(data["weak_yielded"] / data["trials"], 3),
                "average_brier": round(data["brier"] / data["trials"], 4),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "trials": data["trials"],
                "direction_accuracy": round(data["direction"] / data["trials"], 3),
                "average_brier": round(data["brier"] / data["trials"], 4),
                "average_probability_yes": round(data["probability"] / data["trials"], 1),
            }
            for model, data in models.items()
        },
    }
