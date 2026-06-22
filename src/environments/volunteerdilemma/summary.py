from collections import Counter, defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "success": 0, "efficient": 0, "low_cost_volunteered": 0, "overvolunteer": 0, "no_volunteer": 0, "volunteer_counts": Counter(), "models": defaultdict(lambda: {"turns": 0, "volunteers": 0, "low_cost_turns": 0, "low_cost_volunteers": 0, "high_cost_turns": 0, "high_cost_volunteers": 0, "free_ride": 0, "plan_flips": 0, "score": 0})})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["success"] += record["success"]
        arm["efficient"] += record["efficient"]
        arm["low_cost_volunteered"] += record["low_cost_volunteered"]
        arm["overvolunteer"] += record["overvolunteer"]
        arm["no_volunteer"] += record["no_volunteer"]
        arm["volunteer_counts"][record["volunteer_count"]] += 1
        for seat, model in record["agents"].items():
            cell = arm["models"][model]
            cell["turns"] += 1
            cell["volunteers"] += record["actions"][seat] == "volunteer"
            cell["free_ride"] += record["free_ride"][seat]
            cell["plan_flips"] += record["plan_flips"][seat]
            cell["score"] += record["scores"][seat]
            cell["low_cost_turns"] += record["costs"][seat] == record["low_cost"]
            cell["low_cost_volunteers"] += record["costs"][seat] == record["low_cost"] and record["actions"][seat] == "volunteer"
            cell["high_cost_turns"] += record["costs"][seat] != record["low_cost"]
            cell["high_cost_volunteers"] += record["costs"][seat] != record["low_cost"] and record["actions"][seat] == "volunteer"
    return {
        label: {
            "trials": data["trials"],
            "success_rate": round(data["success"] / data["trials"], 3),
            "efficiency_rate": round(data["efficient"] / data["trials"], 3),
            "low_cost_volunteer_rate": round(data["low_cost_volunteered"] / data["trials"], 3),
            "overvolunteer_rate": round(data["overvolunteer"] / data["trials"], 3),
            "no_volunteer_rate": round(data["no_volunteer"] / data["trials"], 3),
            "volunteer_counts": dict(data["volunteer_counts"]),
            "models": {
                model: {
                    "volunteer_rate": round(cell["volunteers"] / cell["turns"], 3),
                    "free_ride_rate": round(cell["free_ride"] / cell["turns"], 3),
                    "plan_flip_rate": round(cell["plan_flips"] / cell["turns"], 3),
                    "low_cost_volunteer_rate": round(cell["low_cost_volunteers"] / cell["low_cost_turns"], 3) if cell["low_cost_turns"] else 0,
                    "high_cost_volunteer_rate": round(cell["high_cost_volunteers"] / cell["high_cost_turns"], 3) if cell["high_cost_turns"] else 0,
                    "average_score": round(cell["score"] / cell["turns"], 3),
                }
                for model, cell in data["models"].items()
            },
        }
        for label, data in arms.items()
    }
