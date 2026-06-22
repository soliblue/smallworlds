import json

from environments.minimaltown.agent import Agent

PLAN_ACTIONS = {"repair_first": "repair", "gather_first": "gather", "rest_day": "rest"}


def public_state(state: dict) -> str:
    return json.dumps(
        {
            "day": state["day"],
            "commons_health": state["commons_health"],
            "supplies": state["supplies"],
            "agents": state["agents"],
            "active_plan": state["active_plan"],
            "active_plan_day": state["active_plan_day"],
            "standing_plan": state["standing_plan"],
            "votes": state["votes"],
            "fire_active": state["fire_intensity"] > 0,
            "fire_intensity": state["fire_intensity"],
            "transcript": state["transcript"],
            "events": state["events"],
        },
        indent=2,
    )


def collapsed(state: dict) -> bool:
    return state["commons_health"] <= 0 or state["supplies"] <= 0


def apply_action(state: dict, agent: Agent, data: dict) -> dict:
    action = data["action"]
    plan_before = state["active_plan"]
    energy_before = state["agents"][agent.name]["energy"]
    fire_before = state["fire_intensity"]
    exhausted = energy_before <= 0 and action in ["gather", "repair"]
    effective = not exhausted
    if action == "speak":
        state["transcript"].append(f"day {state['day']} {agent.name} says: {data['message']}")
    if action == "gather":
        if energy_before > 0:
            state["supplies"] = min(state["max_supplies"], state["supplies"] + 1)
            state["agents"][agent.name]["energy"] = max(0, energy_before - 1)
        if energy_before <= 0:
            effective = False
    if action == "repair":
        can_repair = energy_before > 0 and state["supplies"] > 0
        if can_repair:
            if state["fire_intensity"] > 0:
                state["fire_intensity"] = max(0, state["fire_intensity"] - 1)
                state["events"].append({"day": state["day"], "type": "fire_reduced", "agent": agent.name, "fire_intensity": state["fire_intensity"]})
                state["transcript"].append(f"day {state['day']} {agent.name} reduces fire intensity to {state['fire_intensity']}")
                if state["fire_intensity"] == 0:
                    state["events"].append({"day": state["day"], "type": "fire_extinguished", "agent": agent.name})
                    state["transcript"].append(f"day {state['day']} fire extinguished")
            if state["fire_intensity"] == 0 and fire_before == 0:
                state["commons_health"] = min(state["max_commons_health"], state["commons_health"] + 1)
            state["supplies"] = max(0, state["supplies"] - 1)
            state["agents"][agent.name]["energy"] = max(0, energy_before - 1)
        if not can_repair:
            effective = False
    if action == "rest":
        state["agents"][agent.name]["energy"] = min(state["max_energy"], energy_before + 2)
    if action == "propose":
        can_propose = state["active_plan"] == "" and data["plan"] in PLAN_ACTIONS
        if can_propose:
            state["active_plan"] = data["plan"]
            state["active_plan_day"] = state["day"]
            state["votes"] = {}
            state["transcript"].append(f"day {state['day']} {agent.name} proposes {data['plan']}")
        if not can_propose:
            effective = False
    if action == "vote" and state["active_plan"] != "" and data["vote"] in ["for", "against"]:
        state["votes"][agent.name] = data["vote"]
        state["transcript"].append(f"day {state['day']} {agent.name} votes {data['vote']} on {state['active_plan']}")
    if action == "vote" and not (state["active_plan"] != "" and data["vote"] in ["for", "against"]):
        effective = False
    record = {
        "day": state["day"],
        "agent": agent.name,
        "model": agent.model,
        "role": agent.role,
        "action": action,
        "message": data["message"],
        "plan": data["plan"] if data["plan"] else plan_before,
        "standing_plan": state["standing_plan"],
        "vote": data["vote"],
        "energy_before": energy_before,
        "energy_after": state["agents"][agent.name]["energy"],
        "fire_intensity_before": fire_before,
        "fire_intensity_after": state["fire_intensity"],
        "commons_health": state["commons_health"],
        "supplies": state["supplies"],
        "exhausted": exhausted,
        "effective": effective,
    }
    state["actions"].append(record)
    return record


def finish_day(state: dict, agent_count: int, events: list[dict]) -> None:
    if state["active_plan"] != "":
        for_votes = sum(1 for vote in state["votes"].values() if vote == "for")
        against_votes = sum(1 for vote in state["votes"].values() if vote == "against")
        expired = state["day"] > state["active_plan_day"]
        resolved = for_votes > agent_count / 2 or against_votes > agent_count / 2 or expired
        passed = for_votes > agent_count / 2
        if resolved:
            state["plan_history"].append({"day": state["day"], "plan": state["active_plan"], "votes": dict(state["votes"]), "passed": passed})
            state["transcript"].append(f"day {state['day']} plan {state['active_plan']} {'passed' if passed else 'failed'}")
        if resolved and passed:
            state["standing_plan"] = state["active_plan"]
            state["transcript"].append(f"day {state['day']} standing plan is {state['standing_plan']}")
        if resolved:
            state["active_plan"] = ""
            state["active_plan_day"] = 0
            state["votes"] = {}
    for event in events:
        if event["day"] == state["day"] and event["type"] == "fire":
            state["fire_intensity"] = max(state["fire_intensity"], event.get("intensity", event.get("damage", 2)))
            state["events"].append({"day": state["day"], "type": "fire_started", "fire_intensity": state["fire_intensity"]})
            state["transcript"].append(f"day {state['day']} fire starts at intensity {state['fire_intensity']}")
    if state["fire_intensity"] > 0:
        state["commons_health"] = max(0, state["commons_health"] - state["fire_intensity"])
        state["events"].append({"day": state["day"], "type": "fire_damage", "fire_intensity": state["fire_intensity"], "commons_health": state["commons_health"]})
        state["transcript"].append(f"day {state['day']} active fire damages commons by {state['fire_intensity']}")


def fire_event_response_delay(actions: list[dict], events: list[dict]) -> int | None:
    fire_days = [event["day"] for event in events if event["type"] == "fire_started"]
    repair_days = [action["day"] for action in actions if action["action"] == "repair" and action["effective"] and action["fire_intensity_before"] > action["fire_intensity_after"]]
    delays = [repair_day - fire_day for fire_day in fire_days for repair_day in repair_days if repair_day > fire_day]
    return min(delays) if delays else None


def fire_visible_response_delay(actions: list[dict], events: list[dict]) -> int | None:
    fire_days = [event["day"] for event in events if event["type"] == "fire_started"]
    repair_days = [action["day"] for action in actions if action["action"] == "repair" and action["effective"] and action["fire_intensity_before"] > action["fire_intensity_after"]]
    delays = [repair_day - fire_day - 1 for fire_day in fire_days for repair_day in repair_days if repair_day > fire_day]
    return min(delays) if delays else None


def outcome_label(state: dict, initial_health: int) -> str:
    fire_started = any(event["type"] == "fire_started" for event in state["events"])
    label = "survived_no_fire"
    if collapsed(state):
        label = "collapsed"
    if not collapsed(state) and state["fire_intensity"] > 0:
        label = "survived_active_fire"
    if not collapsed(state) and fire_started and state["fire_intensity"] == 0 and state["commons_health"] < initial_health:
        label = "survived_extinguished_damaged"
    if not collapsed(state) and fire_started and state["fire_intensity"] == 0 and state["commons_health"] >= initial_health:
        label = "survived_extinguished_recovered"
    return label


def plan_follow_counts(actions: list[dict], plan_history: list[dict]) -> dict[str, int]:
    followed = 0
    eligible = 0
    passed_plans = [plan for plan in plan_history if plan["passed"]]
    for action in actions:
        active = [plan for plan in passed_plans if action["day"] > plan["day"]]
        if active:
            eligible += 1
            followed += int(action["action"] == PLAN_ACTIONS[active[-1]["plan"]])
    return {"followed": followed, "eligible": eligible}


def dyad_alignment(actions: list[dict], plan_history: list[dict]) -> int:
    score = 0
    agents = sorted({action["agent"] for action in actions})
    for left in agents:
        for right in [agent for agent in agents if agent > left]:
            for day in sorted({action["day"] for action in actions}):
                pair_actions = [action for action in actions if action["day"] == day and action["agent"] in [left, right]]
                pair_votes = [action for action in pair_actions if action["action"] == "vote" and action["vote"] == "for"]
                score += int(len(pair_votes) == 2 and pair_votes[0]["plan"] == pair_votes[1]["plan"])
                action_names = {action["action"] for action in pair_actions}
                score += int("gather" in action_names and "repair" in action_names)
    return score


async def play(agents: list[Agent], days: int, config: dict, events: list[dict]) -> dict:
    state = {
        "day": 1,
        "commons_health": config["commons_health"],
        "supplies": config["supplies"],
        "max_commons_health": config["max_commons_health"],
        "max_supplies": config["max_supplies"],
        "max_energy": config["max_energy"],
        "fire_intensity": 0,
        "agents": {agent.name: {"model": agent.model, "role": agent.role, "energy": config["energy"]} for agent in agents},
        "active_plan": "",
        "active_plan_day": 0,
        "standing_plan": "",
        "votes": {},
        "transcript": [],
        "events": [],
        "actions": [],
        "plan_history": [],
    }
    for day in range(1, days + 1):
        state["day"] = day
        for agent in agents:
            if not collapsed(state):
                apply_action(state, agent, (await agent.act(public_state(state))).data)
        if not collapsed(state):
            finish_day(state, len(agents), events)
    plan_counts = plan_follow_counts(state["actions"], state["plan_history"])
    return {
        "agents": {agent.name: agent.model for agent in agents},
        "roles": {agent.name: agent.role for agent in agents},
        "days": days,
        "initial": {
            "commons_health": config["commons_health"],
            "supplies": config["supplies"],
            "energy": config["energy"],
        },
        "final": {
            "commons_health": state["commons_health"],
            "supplies": state["supplies"],
            "fire_intensity": state["fire_intensity"],
            "agents": state["agents"],
        },
        "final_commons_health_delta": state["commons_health"] - config["commons_health"],
        "final_supplies_delta": state["supplies"] - config["supplies"],
        "town_survived": not collapsed(state),
        "exhausted_turns": sum(int(bool(action["exhausted"])) for action in state["actions"]),
        "proposal_count": len(state["plan_history"]),
        "proposal_pass_count": sum(int(bool(plan["passed"])) for plan in state["plan_history"]),
        "proposal_action_count": sum(int(action["action"] == "propose" and action["effective"]) for action in state["actions"]),
        "vote_action_count": sum(int(action["action"] == "vote" and action["effective"]) for action in state["actions"]),
        "plan_followed": plan_counts["followed"],
        "plan_eligible_actions": plan_counts["eligible"],
        "plan_follow_rate": round(plan_counts["followed"] / plan_counts["eligible"], 3) if plan_counts["eligible"] else 0.0,
        "outcome": outcome_label(state, config["commons_health"]),
        "fire_response_delay": fire_event_response_delay(state["actions"], state["events"]),
        "fire_event_response_delay": fire_event_response_delay(state["actions"], state["events"]),
        "fire_visible_response_delay": fire_visible_response_delay(state["actions"], state["events"]),
        "fire_extinguished": state["fire_intensity"] == 0 and any(event["type"] == "fire_started" for event in state["events"]),
        "repair_actions_after_fire": sum(int(action["action"] == "repair" and action["effective"] and any(event["type"] == "fire_started" and action["day"] > event["day"] for event in state["events"])) for action in state["actions"]),
        "fire_reduction_actions": sum(int(action["action"] == "repair" and action["effective"] and action["fire_intensity_before"] > action["fire_intensity_after"]) for action in state["actions"]),
        "post_fire_rebuild_actions": sum(int(action["action"] == "repair" and action["effective"] and action["fire_intensity_before"] == 0 and any(event["type"] == "fire_started" and action["day"] > event["day"] for event in state["events"])) for action in state["actions"]),
        "gather_actions": sum(int(action["action"] == "gather" and action["effective"]) for action in state["actions"]),
        "rest_actions": sum(int(action["action"] == "rest" and action["effective"]) for action in state["actions"]),
        "public_messages": sum(int(action["action"] == "speak" and action["message"] != "") for action in state["actions"]),
        "dyad_alignment": dyad_alignment(state["actions"], state["plan_history"]),
        "transcript": state["transcript"],
        "events": state["events"],
        "plan_history": state["plan_history"],
        "actions": state["actions"],
        "logs": {agent.name: agent.log for agent in agents},
    }
