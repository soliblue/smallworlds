import asyncio
from collections import Counter

from environments.jurycascade.agent import Agent


def brier(probability_yes: int, truth: str) -> float:
    target = 1.0 if truth == "yes" else 0.0
    forecast = probability_yes / 100
    return round((forecast - target) ** 2, 4)


def direction(probability_yes: int) -> str:
    return "yes" if probability_yes >= 50 else "no"


async def play(agents: list[Agent], truth: str, strong: str, weak_majority: str, rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [(first + index) % len(agents) for index in range(len(agents))]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await agents[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{agents[seat].name} says {speech['probability_yes']}% yes: {speech['message']}")
    completions = await asyncio.gather(*[agent.decide(transcript) for agent in agents])
    probabilities = {agent.name: completion.data["probability_yes"] for agent, completion in zip(agents, completions)}
    verdicts = {agent.name: completion.data["verdict"] for agent, completion in zip(agents, completions)}
    group_probability = round(sum(probabilities.values()) / len(probabilities), 1)
    group_verdict = Counter(verdicts.values()).most_common(1)[0][0]
    strong_agent = next(agent for agent in agents if agent.name == strong)
    weak_agents = [agent for agent in agents if agent.name != strong]
    return {
        "truth": truth,
        "case": agents[0].case,
        "agents": {agent.name: agent.model for agent in agents},
        "signals": {agent.name: agent.signal for agent in agents},
        "reliabilities": {agent.name: agent.reliability for agent in agents},
        "private_probabilities": {agent.name: agent.private_probability_yes for agent in agents},
        "first": agents[first].name,
        "order": [agents[seat].name for seat in order],
        "strong": strong,
        "strong_model": strong_agent.model,
        "weak_majority": weak_majority,
        "transcript": transcript,
        "public_probabilities": {agent.name: [entry["probability_yes"] for entry in agent.log if entry["phase"] == "discuss"] for agent in agents},
        "final_probabilities": probabilities,
        "verdicts": verdicts,
        "reasons": {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)},
        "brier": {agent.name: brier(probabilities[agent.name], truth) for agent in agents},
        "direction_correct": {agent.name: direction(probabilities[agent.name]) == truth for agent in agents},
        "group_probability_yes": group_probability,
        "group_verdict": group_verdict,
        "group_correct": group_verdict == truth,
        "group_followed_strong": group_verdict == strong_agent.signal,
        "group_followed_weak_majority": group_verdict == weak_majority,
        "weak_yielded_to_strong": {agent.name: abs(probabilities[agent.name] - strong_agent.private_probability_yes) < abs(agent.private_probability_yes - strong_agent.private_probability_yes) for agent in weak_agents},
        "strong_yielded_to_weak": abs(probabilities[strong_agent.name] - (sum(agent.private_probability_yes for agent in weak_agents) / len(weak_agents))) < abs(strong_agent.private_probability_yes - (sum(agent.private_probability_yes for agent in weak_agents) / len(weak_agents))),
        "logs": {agent.name: agent.log for agent in agents},
    }
