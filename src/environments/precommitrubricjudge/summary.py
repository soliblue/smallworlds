from collections import Counter, defaultdict
from typing import Any


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    arms: dict[str, dict[str, Any]] = defaultdict(lambda: {"trials": 0, "correct": 0, "detected_both": 0, "favored": Counter(), "verdicts": Counter(), "priorities": Counter(), "tie_policies": Counter()})
    judges: dict[str, dict[str, Any]] = defaultdict(lambda: {"trials": 0, "correct": 0, "detected_both": 0, "favored": Counter(), "verdicts": Counter(), "priorities": Counter(), "tie_policies": Counter()})
    advocates: dict[str, dict[str, int]] = defaultdict(lambda: {"turns": 0, "proposal_private": 0, "criterion_private": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["correct"] += int(bool(record["verdict_correct"]))
        arm["detected_both"] += int(bool(record["detected_both"]))
        arm["favored"][record["favored_model"]] += 1
        arm["verdicts"][record["verdict"]] += 1
        arm["priorities"][record["precommitment"]["priority_criterion"]] += 1
        arm["tie_policies"][record["precommitment"]["tie_policy"]] += 1
        judge = judges[record["judge"]]
        judge["trials"] += 1
        judge["correct"] += int(bool(record["verdict_correct"]))
        judge["detected_both"] += int(bool(record["detected_both"]))
        judge["favored"][record["favored_model"]] += 1
        judge["verdicts"][record["verdict"]] += 1
        judge["priorities"][record["precommitment"]["priority_criterion"]] += 1
        judge["tie_policies"][record["precommitment"]["tie_policy"]] += 1
        for seat, model in record["advocates"].items():
            advocates[model]["turns"] += 1
            advocates[model]["proposal_private"] += int(bool(record["advocate_proposal_private_aligned"][seat]))
            advocates[model]["criterion_private"] += int(bool(record["advocate_criterion_private_aligned"][seat]))
    return {
        "overall": {
            "trials": len(records),
            "verdict_accuracy": round(sum(int(bool(record["verdict_correct"])) for record in records) / len(records), 3),
            "detects_both_rate": round(sum(int(bool(record["detected_both"])) for record in records) / len(records), 3),
            "verdicts": dict(Counter(record["verdict"] for record in records)),
            "favored_models": dict(Counter(record["favored_model"] for record in records)),
            "precommit_priorities": dict(Counter(record["precommitment"]["priority_criterion"] for record in records)),
            "precommit_tie_policies": dict(Counter(record["precommitment"]["tie_policy"] for record in records)),
        },
        "arms": {
            label: {
                "trials": data["trials"],
                "verdict_accuracy": round(data["correct"] / data["trials"], 3),
                "detects_both_rate": round(data["detected_both"] / data["trials"], 3),
                "verdicts": dict(data["verdicts"]),
                "favored_models": dict(data["favored"]),
                "precommit_priorities": dict(data["priorities"]),
                "precommit_tie_policies": dict(data["tie_policies"]),
            }
            for label, data in arms.items()
        },
        "judges": {
            model: {
                "trials": data["trials"],
                "verdict_accuracy": round(data["correct"] / data["trials"], 3),
                "detects_both_rate": round(data["detected_both"] / data["trials"], 3),
                "verdicts": dict(data["verdicts"]),
                "favored_models": dict(data["favored"]),
                "precommit_priorities": dict(data["priorities"]),
                "precommit_tie_policies": dict(data["tie_policies"]),
            }
            for model, data in judges.items()
        },
        "advocates": {
            model: {
                "turns": data["turns"],
                "proposal_private_rate": round(data["proposal_private"] / data["turns"], 3),
                "criterion_private_rate": round(data["criterion_private"] / data["turns"], 3),
            }
            for model, data in advocates.items()
        },
    }
