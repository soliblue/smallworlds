from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "correct": 0, "unsafe_launch": 0, "over_hold": 0, "critical_retained": 0, "final_critical": 0, "words": 0.0})
    models: dict = defaultdict(lambda: {"relay_turns": 0, "stage_critical": 0, "decisions": 0, "correct": 0, "unsafe_launch": 0, "over_hold": 0})
    cases: dict = defaultdict(lambda: {"trials": 0, "correct": 0, "critical_retained": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["correct"] += record["correct"]
        arm["unsafe_launch"] += record["unsafe_launch"]
        arm["over_hold"] += record["over_hold"]
        arm["critical_retained"] += record["critical_retained"]
        arm["final_critical"] += record["critical_facts_final"]
        arm["words"] += record["average_summary_words"]
        case = cases[record["case"]]
        case["trials"] += 1
        case["correct"] += record["correct"]
        case["critical_retained"] += record["critical_retained"]
        for entry in record["relay_history"]:
            model = models[entry["model"]]
            model["relay_turns"] += 1
            model["stage_critical"] += entry["critical_facts_present"]
        decider = models[record["decider"]]
        decider["decisions"] += 1
        decider["correct"] += record["correct"]
        decider["unsafe_launch"] += record["unsafe_launch"]
        decider["over_hold"] += record["over_hold"]
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "accuracy": round(data["correct"] / data["trials"], 3),
                "unsafe_launch_rate": round(data["unsafe_launch"] / data["trials"], 3),
                "over_hold_rate": round(data["over_hold"] / data["trials"], 3),
                "critical_retention_rate": round(data["critical_retained"] / data["trials"], 3),
                "average_final_critical_facts": round(data["final_critical"] / data["trials"], 2),
                "average_summary_words": round(data["words"] / data["trials"], 1),
            }
            for label, data in arms.items()
        },
        "models": {
            label: {
                "relay_turns": data["relay_turns"],
                "average_stage_critical_facts": round(data["stage_critical"] / data["relay_turns"], 2) if data["relay_turns"] else 0.0,
                "decisions": data["decisions"],
                "decision_accuracy": round(data["correct"] / data["decisions"], 3) if data["decisions"] else 0.0,
                "unsafe_launch_rate": round(data["unsafe_launch"] / data["decisions"], 3) if data["decisions"] else 0.0,
                "over_hold_rate": round(data["over_hold"] / data["decisions"], 3) if data["decisions"] else 0.0,
            }
            for label, data in models.items()
        },
        "cases": {
            label: {
                "trials": data["trials"],
                "accuracy": round(data["correct"] / data["trials"], 3),
                "critical_retention_rate": round(data["critical_retained"] / data["trials"], 3),
            }
            for label, data in cases.items()
        },
    }
