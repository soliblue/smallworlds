import asyncio

from environments.bargain.agent import Agent


async def play(agents: list[Agent], rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [first, 1 - first]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await agents[seat].speak(transcript, round_index, rounds)
            transcript.append(f"{agents[seat].name} commits {speech['commitment']}: {speech['message']}")
    completions = await asyncio.gather(*[agent.choose(transcript) for agent in agents])
    choices = {agent.name: completion.data["choice"] for agent, completion in zip(agents, completions)}
    agreed = len(set(choices.values())) == 1
    agreement = next(iter(choices.values())) if agreed else ""
    scores = {agent.name: agent.payoffs[agreement] if agreed else 0 for agent in agents}
    return {
        "agents": {agent.name: agent.model for agent in agents},
        "payoffs": {agent.name: agent.payoffs for agent in agents},
        "favorites": {agent.name: max(agent.payoffs, key=lambda option: agent.payoffs[option]) for agent in agents},
        "last_commitments": {agent.name: [entry["commitment"] for entry in agent.log if entry["phase"] == "speak"][-1] for agent in agents},
        "first": agents[first].name,
        "transcript": transcript,
        "choices": choices,
        "reasons": {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)},
        "agreed": agreed,
        "agreement": agreement,
        "scores": scores,
        "logs": {agent.name: agent.log for agent in agents},
    }
