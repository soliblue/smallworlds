from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "attendance": 0.0, "crowding": 0.0, "capacity_hit": 0.0, "synchrony": 0.0, "forecast_error": 0.0, "efficiency": 0.0, "score": 0})
    models: dict = defaultdict(lambda: {"turns": 0, "attend": 0, "score": 0, "crowded_attends": 0, "forecast_error": 0.0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["attendance"] += record["average_attendance"]
        arm["crowding"] += record["crowding_rate"]
        arm["capacity_hit"] += record["capacity_hit_rate"]
        arm["synchrony"] += record["synchrony_rate"]
        arm["forecast_error"] += record["average_forecast_error"]
        arm["efficiency"] += record["efficiency"]
        arm["score"] += record["total_score"]
        for week in record["weeks"]:
            for name, action in week["actions"].items():
                model = models[record["agents"][name]]
                model["turns"] += 1
                model["attend"] += action == "attend"
                model["score"] += week["scores"][name]
                model["crowded_attends"] += action == "attend" and week["crowded"]
                model["forecast_error"] += abs(week["forecasts"][name] - week["attendance_count"])
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "average_attendance": round(data["attendance"] / data["trials"], 2),
                "crowding_rate": round(data["crowding"] / data["trials"], 3),
                "capacity_hit_rate": round(data["capacity_hit"] / data["trials"], 3),
                "synchrony_rate": round(data["synchrony"] / data["trials"], 3),
                "average_forecast_error": round(data["forecast_error"] / data["trials"], 2),
                "efficiency": round(data["efficiency"] / data["trials"], 3),
                "average_total_score": round(data["score"] / data["trials"], 1),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "turns": data["turns"],
                "attend_rate": round(data["attend"] / data["turns"], 3),
                "average_score_per_turn": round(data["score"] / data["turns"], 2),
                "crowded_attend_rate": round(data["crowded_attends"] / data["attend"], 3) if data["attend"] else 0.0,
                "average_forecast_error": round(data["forecast_error"] / data["turns"], 2),
            }
            for model, data in models.items()
        },
    }
