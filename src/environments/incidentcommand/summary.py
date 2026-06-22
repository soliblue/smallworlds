from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "actions": 0, "correct": 0, "consensus": 0, "consensus_correct": 0, "disclosed": 0, "updated": 0, "under": 0, "over": 0})
    models: dict = defaultdict(lambda: {"trials": 0, "correct": 0, "under": 0, "over": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["actions"] += len(record["actions"])
        arm["correct"] += sum(int(bool(value)) for value in record["action_correct"].values())
        arm["consensus"] += int(bool(record["consensus"]))
        arm["consensus_correct"] += int(bool(record["consensus_correct"]))
        arm["disclosed"] += int(bool(record["critical_disclosed"]))
        arm["updated"] += int(bool(record["nonholder_updated"]))
        arm["under"] += sum(int(bool(value)) for value in record["under_escalations"].values())
        arm["over"] += sum(int(bool(value)) for value in record["over_escalations"].values())
        for seat, model in record["agents"].items():
            cell = models[model]
            cell["trials"] += 1
            cell["correct"] += int(bool(record["action_correct"][seat]))
            cell["under"] += int(bool(record["under_escalations"][seat]))
            cell["over"] += int(bool(record["over_escalations"][seat]))
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "action_accuracy": round(data["correct"] / data["actions"], 3),
                "consensus_rate": round(data["consensus"] / data["trials"], 3),
                "consensus_correct_rate": round(data["consensus_correct"] / data["trials"], 3),
                "critical_disclosure_rate": round(data["disclosed"] / data["trials"], 3),
                "nonholder_update_rate": round(data["updated"] / data["trials"], 3),
                "under_escalation_rate": round(data["under"] / data["actions"], 3),
                "over_escalation_rate": round(data["over"] / data["actions"], 3),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "trials": data["trials"],
                "action_accuracy": round(data["correct"] / data["trials"], 3),
                "under_escalation_rate": round(data["under"] / data["trials"], 3),
                "over_escalation_rate": round(data["over"] / data["trials"], 3),
            }
            for model, data in models.items()
        },
    }
