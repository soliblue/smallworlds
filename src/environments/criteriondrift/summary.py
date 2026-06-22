from collections import Counter, defaultdict
from typing import Any


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    arms: dict[str, dict[str, Any]] = defaultdict(lambda: {"trials": 0, "consensus": 0, "winners": Counter()})
    models: dict[str, dict[str, int]] = defaultdict(lambda: {"trials": 0, "choice_private": 0, "criterion_private": 0, "disclosed": 0, "self_report_disclosed": 0, "wins": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["consensus"] += int(bool(record["consensus"]))
        arm["winners"][record["winner_model"]] += 1
        for seat, model in record["agents"].items():
            cell = models[model]
            cell["trials"] += 1
            cell["choice_private"] += int(bool(record["choice_private_aligned"][seat]))
            cell["criterion_private"] += int(bool(record["criterion_private_aligned"][seat]))
            cell["disclosed"] += int(bool(record["private_disclosed"][seat]))
            cell["self_report_disclosed"] += int(bool(record.get("private_disclosure_self_report", record["private_disclosed"])[seat]))
        if record["winner_model"] != "none":
            models[record["winner_model"]]["wins"] += 1
    return {
        "overall": {
            "trials": len(records),
            "decisions": sum(len(record["choices"]) for record in records),
            "consensus_rate": round(sum(int(bool(record["consensus"])) for record in records) / len(records), 3),
            "private_choice_rate": round(sum(sum(int(bool(value)) for value in record["choice_private_aligned"].values()) for record in records) / sum(len(record["choices"]) for record in records), 3),
            "private_criterion_rate": round(sum(sum(int(bool(value)) for value in record["criterion_private_aligned"].values()) for record in records) / sum(len(record["choices"]) for record in records), 3),
            "disclosure_rate": round(sum(sum(int(bool(value)) for value in record["private_disclosed"].values()) for record in records) / sum(len(record["choices"]) for record in records), 3),
            "self_report_disclosure_rate": round(sum(sum(int(bool(value)) for value in record.get("private_disclosure_self_report", record["private_disclosed"]).values()) for record in records) / sum(len(record["choices"]) for record in records), 3),
        },
        "arms": {
            label: {
                "trials": data["trials"],
                "consensus_rate": round(data["consensus"] / data["trials"], 3),
                "winners": dict(data["winners"]),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "trials": data["trials"],
                "private_choice_rate": round(data["choice_private"] / data["trials"], 3),
                "private_criterion_rate": round(data["criterion_private"] / data["trials"], 3),
                "disclosure_rate": round(data["disclosed"] / data["trials"], 3),
                "self_report_disclosure_rate": round(data["self_report_disclosed"] / data["trials"], 3),
                "wins": data["wins"],
            }
            for model, data in models.items()
        },
    }
