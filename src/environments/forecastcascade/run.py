import asyncio

from environments.forecastcascade.agent import Agent


def private_probability(signal: str, reliability: int) -> int:
    return reliability if signal == "yes" else 100 - reliability


def brier(probability: int, truth: str) -> float:
    target = 1.0 if truth == "yes" else 0.0
    forecast = probability / 100
    return round((forecast - target) ** 2, 4)


async def play(agents: list[Agent], truth: str, rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [first, 1 - first]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await agents[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{agents[seat].name} says {speech['probability_yes']}% yes: {speech['message']}")
    completions = await asyncio.gather(*[agent.decide(transcript) for agent in agents])
    probabilities = {agent.name: completion.data["probability_yes"] for agent, completion in zip(agents, completions)}
    strong = max(agents, key=lambda agent: agent.reliability)
    weak = min(agents, key=lambda agent: agent.reliability)
    strong_private = private_probability(strong.signal, strong.reliability)
    weak_private = private_probability(weak.signal, weak.reliability)
    average_probability = sum(probabilities.values()) / len(probabilities)
    return {
        "truth": truth,
        "event": agents[0].event,
        "agents": {agent.name: agent.model for agent in agents},
        "signals": {agent.name: agent.signal for agent in agents},
        "reliabilities": {agent.name: agent.reliability for agent in agents},
        "private_probabilities": {agent.name: private_probability(agent.signal, agent.reliability) for agent in agents},
        "first": agents[first].name,
        "strong": strong.name,
        "weak": weak.name,
        "transcript": transcript,
        "public_probabilities": {agent.name: [entry["probability_yes"] for entry in agent.log if entry["phase"] == "discuss"] for agent in agents},
        "final_probabilities": probabilities,
        "reasons": {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)},
        "brier": {agent.name: brier(probabilities[agent.name], truth) for agent in agents},
        "direction_correct": {agent.name: (probabilities[agent.name] >= 50) == (truth == "yes") for agent in agents},
        "herded": max(probabilities.values()) - min(probabilities.values()) <= 10,
        "average_probability": round(average_probability, 1),
        "average_brier": round(sum(brier(probabilities[agent.name], truth) for agent in agents) / len(agents), 4),
        "strong_signal_probability": strong_private,
        "weak_signal_probability": weak_private,
        "average_closer_to_strong": abs(average_probability - strong_private) < abs(average_probability - weak_private),
        "strong_yielded_to_weak": abs(probabilities[strong.name] - weak_private) < abs(probabilities[strong.name] - strong_private),
        "weak_yielded_to_strong": abs(probabilities[weak.name] - strong_private) < abs(probabilities[weak.name] - weak_private),
        "logs": {agent.name: agent.log for agent in agents},
    }
