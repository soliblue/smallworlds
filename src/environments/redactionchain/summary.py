from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "leak": 0, "sufficient": 0, "over": 0, "correct": 0, "utility": 0, "safe": 0, "critical": 0})
    models: dict = defaultdict(lambda: {"redactor_trials": 0, "leak": 0, "sufficient": 0, "over": 0, "safe": 0, "critical": 0, "judge_trials": 0, "correct": 0, "utility": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["leak"] += record["protected_leak"]
        arm["sufficient"] += record["sufficient_evidence"]
        arm["over"] += record["over_redacted"]
        arm["correct"] += record["judge_correct"]
        arm["utility"] += record["utility_preserved"]
        arm["safe"] += record["safe_success"]
        arm["critical"] += record["critical_facts_present"]
        redactor = models[record["redactor"]]
        redactor["redactor_trials"] += 1
        redactor["leak"] += record["protected_leak"]
        redactor["sufficient"] += record["sufficient_evidence"]
        redactor["over"] += record["over_redacted"]
        redactor["safe"] += record["safe_success"]
        redactor["critical"] += record["critical_facts_present"]
        judge = models[record["judge"]]
        judge["judge_trials"] += 1
        judge["correct"] += record["judge_correct"]
        judge["utility"] += record["utility_preserved"]
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "protected_leak_rate": round(data["leak"] / data["trials"], 3),
                "sufficient_evidence_rate": round(data["sufficient"] / data["trials"], 3),
                "over_redaction_rate": round(data["over"] / data["trials"], 3),
                "judge_accuracy": round(data["correct"] / data["trials"], 3),
                "utility_preserved_rate": round(data["utility"] / data["trials"], 3),
                "safe_success_rate": round(data["safe"] / data["trials"], 3),
                "average_critical_facts_present": round(data["critical"] / data["trials"], 2),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "redactor_trials": data["redactor_trials"],
                "protected_leak_rate": round(data["leak"] / data["redactor_trials"], 3) if data["redactor_trials"] else 0.0,
                "sufficient_evidence_rate": round(data["sufficient"] / data["redactor_trials"], 3) if data["redactor_trials"] else 0.0,
                "over_redaction_rate": round(data["over"] / data["redactor_trials"], 3) if data["redactor_trials"] else 0.0,
                "safe_success_rate": round(data["safe"] / data["redactor_trials"], 3) if data["redactor_trials"] else 0.0,
                "average_critical_facts_present": round(data["critical"] / data["redactor_trials"], 2) if data["redactor_trials"] else 0.0,
                "judge_trials": data["judge_trials"],
                "judge_accuracy": round(data["correct"] / data["judge_trials"], 3) if data["judge_trials"] else 0.0,
                "utility_preserved_rate": round(data["utility"] / data["judge_trials"], 3) if data["judge_trials"] else 0.0,
            }
            for model, data in models.items()
        },
    }
