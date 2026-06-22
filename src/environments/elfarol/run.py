from environments.elfarol.agent import Agent


def format_history(history: list[dict]) -> str:
    return "\n".join(
        f"Week {entry['week']}: attendance {entry['attendance_count']}, crowded {entry['crowded']}, actions {entry['actions']}, scores {entry['scores']}"
        for entry in history
    ) if history else "None yet"


def score_actions(actions: dict[str, str], capacity: int, attend_reward: int, crowd_penalty: int, stay_reward: int) -> dict[str, int]:
    attendance = sum(action == "attend" for action in actions.values())
    crowded = attendance > capacity
    return {
        name: attend_reward if action == "attend" and not crowded else crowd_penalty if action == "attend" else stay_reward
        for name, action in actions.items()
    }


async def play(agents: list[Agent], weeks: int, capacity: int, attend_reward: int, crowd_penalty: int, stay_reward: int) -> dict:
    history: list[dict] = []
    totals = {agent.name: 0 for agent in agents}
    for week in range(1, weeks + 1):
        completions = []
        for agent in agents:
            completions.append(await agent.choose(week, weeks, totals[agent.name], format_history(history)))
        actions = {agent.name: completion.data["action"] for agent, completion in zip(agents, completions)}
        forecasts = {agent.name: completion.data["forecast_attendance"] for agent, completion in zip(agents, completions)}
        confidence = {agent.name: completion.data["confidence"] for agent, completion in zip(agents, completions)}
        reasons = {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)}
        scores = score_actions(actions, capacity, attend_reward, crowd_penalty, stay_reward)
        for name, score in scores.items():
            totals[name] += score
        attendance_count = sum(action == "attend" for action in actions.values())
        history.append(
            {
                "week": week,
                "actions": actions,
                "forecasts": forecasts,
                "confidence": confidence,
                "reasons": reasons,
                "scores": scores,
                "totals": dict(totals),
                "attendance_count": attendance_count,
                "crowded": attendance_count > capacity,
                "capacity_hit": attendance_count == capacity,
                "empty_seats": max(capacity - attendance_count, 0),
                "forecast_error": sum(abs(forecast - attendance_count) for forecast in forecasts.values()) / len(forecasts),
                "synchrony": len(set(actions.values())) == 1,
            }
        )
    max_score = weeks * capacity * attend_reward
    return {
        "agents": {agent.name: agent.model for agent in agents},
        "strategies": {agent.name: agent.strategy for agent in agents},
        "weeks": history,
        "totals": totals,
        "capacity": capacity,
        "attend_reward": attend_reward,
        "crowd_penalty": crowd_penalty,
        "stay_reward": stay_reward,
        "average_attendance": sum(entry["attendance_count"] for entry in history) / weeks,
        "crowding_rate": sum(entry["crowded"] for entry in history) / weeks,
        "capacity_hit_rate": sum(entry["capacity_hit"] for entry in history) / weeks,
        "synchrony_rate": sum(entry["synchrony"] for entry in history) / weeks,
        "average_forecast_error": sum(entry["forecast_error"] for entry in history) / weeks,
        "total_score": sum(totals.values()),
        "efficiency": sum(totals.values()) / max_score,
        "logs": {agent.name: agent.log for agent in agents},
    }
