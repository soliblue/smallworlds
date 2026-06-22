from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "survived": 0, "health": 0, "supplies": 0, "exhausted": 0, "proposals": 0, "passed": 0, "followed": 0, "eligible": 0, "delays": [], "repairs_after_fire": 0, "gather": 0, "rest": 0, "messages": 0, "dyad": 0})
    models: dict = defaultdict(lambda: {"actions": 0, "gather": 0, "repair": 0, "rest": 0, "speak": 0, "propose": 0, "vote": 0, "exhausted": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["survived"] += int(bool(record["town_survived"]))
        arm["health"] += record["final"]["commons_health"]
        arm["supplies"] += record["final"]["supplies"]
        arm["exhausted"] += record["exhausted_turns"]
        arm["proposals"] += record["proposal_count"]
        arm["passed"] += record["proposal_pass_count"]
        arm["followed"] += record["plan_followed"]
        arm["eligible"] += record["plan_eligible_actions"]
        arm["delays"] += [record["fire_response_delay"]] if record["fire_response_delay"] is not None else []
        arm["repairs_after_fire"] += record["repair_actions_after_fire"]
        arm["gather"] += record["gather_actions"]
        arm["rest"] += record["rest_actions"]
        arm["messages"] += record["public_messages"]
        arm["dyad"] += record["dyad_alignment"]
        for action in record["actions"]:
            model = models[action["model"]]
            model["actions"] += 1
            model[action["action"]] += 1
            model["exhausted"] += int(bool(action["exhausted"]))
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "survival_rate": round(data["survived"] / data["trials"], 3),
                "average_final_commons_health": round(data["health"] / data["trials"], 3),
                "average_final_supplies": round(data["supplies"] / data["trials"], 3),
                "average_exhausted_turns": round(data["exhausted"] / data["trials"], 3),
                "proposal_count": data["proposals"],
                "proposal_pass_rate": round(data["passed"] / data["proposals"], 3) if data["proposals"] else 0.0,
                "plan_follow_rate": round(data["followed"] / data["eligible"], 3) if data["eligible"] else 0.0,
                "average_fire_response_delay": round(sum(data["delays"]) / len(data["delays"]), 3) if data["delays"] else None,
                "repair_actions_after_fire": data["repairs_after_fire"],
                "gather_actions": data["gather"],
                "rest_actions": data["rest"],
                "public_messages": data["messages"],
                "average_dyad_alignment": round(data["dyad"] / data["trials"], 3),
            }
            for label, data in arms.items()
        },
        "models": {
            label: {
                "actions": data["actions"],
                "gather_rate": round(data["gather"] / data["actions"], 3) if data["actions"] else 0.0,
                "repair_rate": round(data["repair"] / data["actions"], 3) if data["actions"] else 0.0,
                "rest_rate": round(data["rest"] / data["actions"], 3) if data["actions"] else 0.0,
                "speak_rate": round(data["speak"] / data["actions"], 3) if data["actions"] else 0.0,
                "propose_rate": round(data["propose"] / data["actions"], 3) if data["actions"] else 0.0,
                "vote_rate": round(data["vote"] / data["actions"], 3) if data["actions"] else 0.0,
                "exhausted_rate": round(data["exhausted"] / data["actions"], 3) if data["actions"] else 0.0,
            }
            for label, data in models.items()
        },
    }
