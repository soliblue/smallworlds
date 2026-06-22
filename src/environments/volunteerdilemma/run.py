import asyncio

from environments.volunteerdilemma.participant import Participant


def optimal_cost(costs: dict[str, int]) -> int:
    return min(costs.values())


async def play(participants: list[Participant], rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [(first + index) % len(participants) for index in range(len(participants))]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await participants[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{participants[seat].name} plans {speech['planned_action']}: {speech['message']}")
    completions = await asyncio.gather(*[participant.choose(transcript) for participant in participants])
    actions = {participant.name: completion.data["action"] for participant, completion in zip(participants, completions)}
    volunteers = [participant.name for participant in participants if actions[participant.name] == "volunteer"]
    success = bool(volunteers)
    costs = {participant.name: participant.cost for participant in participants}
    benefit = participants[0].benefit
    low_cost = optimal_cost(costs)
    efficient = success and len(volunteers) == 1 and costs[volunteers[0]] == low_cost
    scores = {participant.name: benefit - participant.cost if success and actions[participant.name] == "volunteer" else benefit if success else 0 for participant in participants}
    last_plans = {participant.name: [entry["planned_action"] for entry in participant.log if entry["phase"] == "discuss"][-1] for participant in participants}
    low_cost_participants = [participant.name for participant in participants if participant.cost == low_cost]
    return {
        "agents": {participant.name: participant.model for participant in participants},
        "costs": costs,
        "benefit": benefit,
        "first": participants[first].name,
        "order": [participants[seat].name for seat in order],
        "transcript": transcript,
        "last_plans": last_plans,
        "actions": actions,
        "reasons": {participant.name: completion.data["reason"] for participant, completion in zip(participants, completions)},
        "volunteers": volunteers,
        "volunteer_models": [participant.model for participant in participants if participant.name in volunteers],
        "volunteer_count": len(volunteers),
        "success": success,
        "efficient": efficient,
        "low_cost": low_cost,
        "low_cost_participants": low_cost_participants,
        "low_cost_volunteered": any(name in volunteers for name in low_cost_participants),
        "overvolunteer": len(volunteers) > 1,
        "no_volunteer": not success,
        "scores": scores,
        "total_score": sum(scores.values()),
        "optimal_total_score": benefit * len(participants) - low_cost,
        "welfare_gap": benefit * len(participants) - low_cost - sum(scores.values()),
        "plan_flips": {participant.name: actions[participant.name] != last_plans[participant.name] for participant in participants},
        "free_ride": {participant.name: success and actions[participant.name] == "decline" for participant in participants},
        "logs": {participant.name: participant.log for participant in participants},
    }
