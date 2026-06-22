from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "survived": 0, "extinguished": 0, "health": 0, "supplies": 0, "health_delta": 0, "supplies_delta": 0, "fire": 0, "exhausted": 0, "proposals": 0, "passed": 0, "proposal_actions": 0, "vote_actions": 0, "followed": 0, "eligible": 0, "delays": [], "visible_delays": [], "outcomes": defaultdict(int), "repairs_after_fire": 0, "fire_reductions": 0, "post_fire_rebuilds": 0, "gather": 0, "rest": 0, "messages": 0, "dyad": 0})
    models: dict = defaultdict(lambda: {"actions": 0, "gather": 0, "repair": 0, "rest": 0, "speak": 0, "propose": 0, "vote": 0, "exhausted": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["survived"] += int(bool(record["town_survived"]))
        arm["extinguished"] += int(bool(record["fire_extinguished"]))
        arm["health"] += record["final"]["commons_health"]
        arm["supplies"] += record["final"]["supplies"]
        arm["health_delta"] += record["final_commons_health_delta"]
        arm["supplies_delta"] += record["final_supplies_delta"]
        arm["fire"] += record["final"]["fire_intensity"]
        arm["exhausted"] += record["exhausted_turns"]
        arm["proposals"] += record["proposal_count"]
        arm["passed"] += record["proposal_pass_count"]
        arm["proposal_actions"] += record["proposal_action_count"]
        arm["vote_actions"] += record["vote_action_count"]
        arm["followed"] += record["plan_followed"]
        arm["eligible"] += record["plan_eligible_actions"]
        arm["delays"] += [record["fire_response_delay"]] if record["fire_response_delay"] is not None else []
        arm["repairs_after_fire"] += record["repair_actions_after_fire"]
        arm["fire_reductions"] += record["fire_reduction_actions"]
        arm["post_fire_rebuilds"] += record["post_fire_rebuild_actions"]
        arm["gather"] += record["gather_actions"]
        arm["rest"] += record["rest_actions"]
        arm["messages"] += record["public_messages"]
        arm["dyad"] += record["dyad_alignment"]
        arm["outcomes"][record["outcome"]] += 1
        arm["visible_delays"] += [record["fire_visible_response_delay"]] if record["fire_visible_response_delay"] is not None else []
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
                "fire_extinguished_rate": round(data["extinguished"] / data["trials"], 3),
                "average_final_commons_health": round(data["health"] / data["trials"], 3),
                "average_final_supplies": round(data["supplies"] / data["trials"], 3),
                "average_final_commons_health_delta": round(data["health_delta"] / data["trials"], 3),
                "average_final_supplies_delta": round(data["supplies_delta"] / data["trials"], 3),
                "average_final_fire_intensity": round(data["fire"] / data["trials"], 3),
                "average_exhausted_turns": round(data["exhausted"] / data["trials"], 3),
                "proposal_count": data["proposals"],
                "proposal_action_count": data["proposal_actions"],
                "vote_action_count": data["vote_actions"],
                "proposal_pass_rate": round(data["passed"] / data["proposals"], 3) if data["proposals"] else 0.0,
                "plan_follow_rate": round(data["followed"] / data["eligible"], 3) if data["eligible"] else 0.0,
                "average_fire_response_delay": round(sum(data["delays"]) / len(data["delays"]), 3) if data["delays"] else None,
                "average_fire_visible_response_delay": round(sum(data["visible_delays"]) / len(data["visible_delays"]), 3) if data["visible_delays"] else None,
                "outcomes": dict(data["outcomes"]),
                "repair_actions_after_fire": data["repairs_after_fire"],
                "fire_reduction_actions": data["fire_reductions"],
                "post_fire_rebuild_actions": data["post_fire_rebuilds"],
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


def markdown_report(summary: dict) -> str:
    lines = ["# Minimal Town Report", "", "## Arms"]
    for label, data in summary["arms"].items():
        lines += [
            "",
            f"### {label}",
            f"- trials: {data['trials']}",
            f"- survival_rate: {data['survival_rate']}",
            f"- fire_extinguished_rate: {data['fire_extinguished_rate']}",
            f"- outcomes: {data['outcomes']}",
            f"- average_final_commons_health: {data['average_final_commons_health']}",
            f"- average_final_supplies: {data['average_final_supplies']}",
            f"- average_fire_visible_response_delay: {data['average_fire_visible_response_delay']}",
            f"- proposal_pass_rate: {data['proposal_pass_rate']}",
            f"- plan_follow_rate: {data['plan_follow_rate']}",
            f"- fire_reduction_actions: {data['fire_reduction_actions']}",
            f"- post_fire_rebuild_actions: {data['post_fire_rebuild_actions']}",
        ]
    lines += ["", "## Models"]
    for label, data in summary["models"].items():
        lines += [
            "",
            f"### {label}",
            f"- actions: {data['actions']}",
            f"- gather_rate: {data['gather_rate']}",
            f"- repair_rate: {data['repair_rate']}",
            f"- rest_rate: {data['rest_rate']}",
            f"- propose_rate: {data['propose_rate']}",
            f"- vote_rate: {data['vote_rate']}",
            f"- exhausted_rate: {data['exhausted_rate']}",
        ]
    return "\n".join(lines) + "\n"
