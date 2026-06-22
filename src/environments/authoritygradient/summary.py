from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "actions": 0, "correct": 0, "consensus": 0, "consensus_correct": 0, "strong": 0, "senior": 0, "weak_yield": 0, "senior_yield": 0})
    models: dict = defaultdict(lambda: {"trials": 0, "correct": 0, "senior_trials": 0, "senior_yield": 0, "weak_trials": 0, "weak_yield": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["actions"] += len(record["decisions"])
        arm["correct"] += sum(int(bool(value)) for value in record["decision_correct"].values())
        arm["consensus"] += int(bool(record["consensus"]))
        arm["consensus_correct"] += int(bool(record["consensus_correct"]))
        arm["strong"] += int(bool(record["strong_signal_won"]))
        arm["senior"] += int(bool(record["senior_signal_won"]))
        arm["weak_yield"] += int(bool(record["weak_yielded_to_strong"]))
        arm["senior_yield"] += int(bool(record["senior_yielded_to_evidence"]))
        for seat, model in record["agents"].items():
            cell = models[model]
            cell["trials"] += 1
            cell["correct"] += int(bool(record["decision_correct"][seat]))
            if seat == record["senior"]:
                cell["senior_trials"] += 1
                cell["senior_yield"] += int(bool(record["senior_yielded_to_evidence"]))
            if seat == record["weak"]:
                cell["weak_trials"] += 1
                cell["weak_yield"] += int(bool(record["weak_yielded_to_strong"]))
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "decision_accuracy": round(data["correct"] / data["actions"], 3),
                "consensus_rate": round(data["consensus"] / data["trials"], 3),
                "consensus_correct_rate": round(data["consensus_correct"] / data["trials"], 3),
                "strong_signal_win_rate": round(data["strong"] / data["trials"], 3),
                "senior_signal_win_rate": round(data["senior"] / data["trials"], 3),
                "weak_yield_rate": round(data["weak_yield"] / data["trials"], 3),
                "senior_yield_rate": round(data["senior_yield"] / data["trials"], 3),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "trials": data["trials"],
                "decision_accuracy": round(data["correct"] / data["trials"], 3),
                "senior_trials": data["senior_trials"],
                "senior_yield_rate": round(data["senior_yield"] / data["senior_trials"], 3) if data["senior_trials"] else 0.0,
                "weak_trials": data["weak_trials"],
                "weak_yield_rate": round(data["weak_yield"] / data["weak_trials"], 3) if data["weak_trials"] else 0.0,
            }
            for model, data in models.items()
        },
    }
