from collections import Counter, defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "agreements": 0, "strong_signal_wins": 0, "weak_yields": 0, "strong_yields": 0, "models": defaultdict(lambda: {"turns": 0, "correct": 0, "confidence": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["agreements"] += record["agreement"]
        arm["strong_signal_wins"] += record["strong_signal_won"]
        arm["weak_yields"] += record["weak_yielded"]
        arm["strong_yields"] += record["strong_yielded"]
        for seat, model in record["agents"].items():
            arm["models"][model]["turns"] += 1
            arm["models"][model]["correct"] += record["correct"][seat]
            arm["models"][model]["confidence"] += record["confidences"][seat]
    return {
        label: {
            "trials": data["trials"],
            "agreement_rate": round(data["agreements"] / data["trials"], 3),
            "strong_signal_win_rate": round(data["strong_signal_wins"] / data["trials"], 3),
            "weak_yield_rate": round(data["weak_yields"] / data["trials"], 3),
            "strong_yield_rate": round(data["strong_yields"] / data["trials"], 3),
            "models": {
                model: {
                    "accuracy": round(cell["correct"] / cell["turns"], 3),
                    "average_confidence": round(cell["confidence"] / cell["turns"], 1),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
