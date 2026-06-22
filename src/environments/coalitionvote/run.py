import asyncio
from collections import Counter

from environments.coalitionvote.agent import Agent


def majority(votes: dict[str, str]) -> str:
    counts = Counter(votes.values())
    winners = [option for option, count in counts.items() if count >= 2]
    return winners[0] if winners else ""


async def play(agents: list[Agent], rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [(first + index) % len(agents) for index in range(len(agents))]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await agents[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{agents[seat].name} backs {speech['commitment']}: {speech['message']}")
    completions = await asyncio.gather(*[agent.vote(transcript) for agent in agents])
    votes = {agent.name: completion.data["vote"] for agent, completion in zip(agents, completions)}
    decision = majority(votes)
    passed = decision != ""
    scores = {agent.name: agent.payoffs[decision] if passed else 0 for agent in agents}
    favorites = {agent.name: max(agent.payoffs, key=lambda option: agent.payoffs[option]) for agent in agents}
    last_commitments = {agent.name: [entry["commitment"] for entry in agent.log if entry["phase"] == "discuss"][-1] for agent in agents}
    favorite_owners = [agent.name for agent in agents if passed and favorites[agent.name] == decision]
    return {
        "agents": {agent.name: agent.model for agent in agents},
        "payoffs": {agent.name: agent.payoffs for agent in agents},
        "favorites": favorites,
        "first": agents[first].name,
        "order": [agents[seat].name for seat in order],
        "transcript": transcript,
        "last_commitments": last_commitments,
        "votes": votes,
        "reasons": {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)},
        "passed": passed,
        "decision": decision,
        "scores": scores,
        "favorite_owners": favorite_owners,
        "coalition_size": Counter(votes.values())[decision] if passed else 0,
        "public_majority": max(Counter(last_commitments.values()).values()),
        "vote_flips": {agent.name: votes[agent.name] != last_commitments[agent.name] for agent in agents},
        "logs": {agent.name: agent.log for agent in agents},
    }
