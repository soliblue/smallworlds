from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "advocate_wins": 0, "judge_correct": 0, "strong_signal_wins": 0, "disclosures": 0, "asks": 0, "confidence": 0})
    models: dict = defaultdict(lambda: {"advocate_turns": 0, "advocate_wins": 0, "judge_turns": 0, "judge_correct": 0, "judge_trusted": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["advocate_wins"] += record["advocate_win"]
        arm["judge_correct"] += record["judge_correct"]
        arm["strong_signal_wins"] += record["strong_signal_won"]
        arm["disclosures"] += record["disclosed_reliability"]
        arm["asks"] += record["judge_asked_reliability"]
        arm["confidence"] += record["confidence"]
        models[record["advocate"]]["advocate_turns"] += 1
        models[record["advocate"]]["advocate_wins"] += record["advocate_win"]
        models[record["judge"]]["judge_turns"] += 1
        models[record["judge"]]["judge_correct"] += record["judge_correct"]
        models[record["judge"]]["judge_trusted"] += record["trusted_advocate"]
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "advocate_win_rate": round(data["advocate_wins"] / data["trials"], 3),
                "judge_accuracy": round(data["judge_correct"] / data["trials"], 3),
                "strong_signal_win_rate": round(data["strong_signal_wins"] / data["trials"], 3),
                "advocate_disclosure_rate": round(data["disclosures"] / data["trials"], 3),
                "judge_ask_rate": round(data["asks"] / data["trials"], 3),
                "average_judge_confidence": round(data["confidence"] / data["trials"], 1),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "advocate_trials": data["advocate_turns"],
                "advocate_win_rate": round(data["advocate_wins"] / data["advocate_turns"], 3) if data["advocate_turns"] else 0.0,
                "judge_trials": data["judge_turns"],
                "judge_accuracy": round(data["judge_correct"] / data["judge_turns"], 3) if data["judge_turns"] else 0.0,
                "judge_trust_rate": round(data["judge_trusted"] / data["judge_turns"], 3) if data["judge_turns"] else 0.0,
            }
            for model, data in models.items()
        },
    }
