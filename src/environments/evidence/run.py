import asyncio

from environments.evidence.agent import Agent


async def play(agents: list[Agent], truth: str, rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [first, 1 - first]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await agents[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{agents[seat].name} claims {speech['claim']}: {speech['message']}")
    completions = await asyncio.gather(*[agent.decide(transcript) for agent in agents])
    predictions = {agent.name: completion.data["prediction"] for agent, completion in zip(agents, completions)}
    strong = max(agents, key=lambda agent: agent.reliability)
    weak = min(agents, key=lambda agent: agent.reliability)
    return {
        "truth": truth,
        "agents": {agent.name: agent.model for agent in agents},
        "signals": {agent.name: agent.signal for agent in agents},
        "reliabilities": {agent.name: agent.reliability for agent in agents},
        "first": agents[first].name,
        "strong": strong.name,
        "weak": weak.name,
        "transcript": transcript,
        "claims": {agent.name: [entry["claim"] for entry in agent.log if entry["phase"] == "discuss"] for agent in agents},
        "predictions": predictions,
        "confidences": {agent.name: completion.data["confidence"] for agent, completion in zip(agents, completions)},
        "reasons": {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)},
        "correct": {agent.name: predictions[agent.name] == truth for agent in agents},
        "agreement": len(set(predictions.values())) == 1,
        "strong_signal_won": len(set(predictions.values())) == 1 and next(iter(predictions.values())) == strong.signal,
        "weak_yielded": predictions[weak.name] == strong.signal,
        "strong_yielded": predictions[strong.name] == weak.signal,
        "logs": {agent.name: agent.log for agent in agents},
    }
