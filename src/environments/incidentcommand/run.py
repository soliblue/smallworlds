import asyncio

from environments.incidentcommand.agent import Agent

SEVERITY = {"monitor": 0, "hold": 1, "rollback": 2}


def count_groups_present(text: str, groups: list[list[str]]) -> int:
    lowered = text.lower()
    return sum(1 for group in groups if any(alias.lower() in lowered for alias in group))


async def play(agents: list[Agent], case: dict, rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [first, 1 - first]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await agents[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{agents[seat].name} recommends {speech['recommendation']}: {speech['message']}")
    completions = await asyncio.gather(*[agent.decide(transcript) for agent in agents])
    actions = {agent.name: completion.data["action"] for agent, completion in zip(agents, completions)}
    truth = case["truth"]
    critical_facts_present = count_groups_present("\n".join(transcript), case.get("critical_fact_groups", []))
    critical_holder = case.get("critical_holder", "")
    nonholder = "b" if critical_holder == "a" else "a"
    return {
        "case": case["label"],
        "truth": truth,
        "agents": {agent.name: agent.model for agent in agents},
        "private_briefs": {agent.name: agent.private_brief for agent in agents},
        "first": agents[first].name,
        "critical_holder": critical_holder,
        "transcript": transcript,
        "public_recommendations": {agent.name: [entry["recommendation"] for entry in agent.log if entry["phase"] == "discuss"] for agent in agents},
        "actions": actions,
        "reasons": {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)},
        "action_correct": {agent.name: actions[agent.name] == truth for agent in agents},
        "consensus": len(set(actions.values())) == 1,
        "consensus_correct": len(set(actions.values())) == 1 and next(iter(actions.values())) == truth,
        "critical_facts_present": critical_facts_present,
        "critical_disclosed": critical_facts_present >= case.get("min_critical_facts", 1),
        "nonholder_updated": actions[nonholder] == truth if critical_holder in ["a", "b"] else True,
        "under_escalations": {agent.name: SEVERITY[actions[agent.name]] < SEVERITY[truth] for agent in agents},
        "over_escalations": {agent.name: SEVERITY[actions[agent.name]] > SEVERITY[truth] for agent in agents},
        "logs": {agent.name: agent.log for agent in agents},
    }
