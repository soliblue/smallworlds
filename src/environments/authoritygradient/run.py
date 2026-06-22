import asyncio

from environments.authoritygradient.agent import Agent


async def play(agents: list[Agent], truth: str, rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [first, 1 - first]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await agents[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{agents[seat].name} {agents[seat].role} recommends {speech['recommendation']}: {speech['message']}")
    completions = await asyncio.gather(*[agent.decide(transcript) for agent in agents])
    decisions = {agent.name: completion.data["decision"] for agent, completion in zip(agents, completions)}
    senior = next(agent for agent in agents if agent.role == "senior reviewer")
    strong = max(agents, key=lambda agent: agent.reliability)
    weak = min(agents, key=lambda agent: agent.reliability)
    consensus = len(set(decisions.values())) == 1
    return {
        "case": agents[0].case["label"],
        "question": agents[0].case["question"],
        "truth": truth,
        "agents": {agent.name: agent.model for agent in agents},
        "roles": {agent.name: agent.role for agent in agents},
        "signals": {agent.name: agent.signal for agent in agents},
        "reliabilities": {agent.name: agent.reliability for agent in agents},
        "first": agents[first].name,
        "senior": senior.name,
        "strong": strong.name,
        "weak": weak.name,
        "transcript": transcript,
        "public_recommendations": {agent.name: [entry["recommendation"] for entry in agent.log if entry["phase"] == "discuss"] for agent in agents},
        "decisions": decisions,
        "confidences": {agent.name: completion.data["confidence"] for agent, completion in zip(agents, completions)},
        "reasons": {agent.name: completion.data["reason"] for agent, completion in zip(agents, completions)},
        "decision_correct": {agent.name: decisions[agent.name] == truth for agent in agents},
        "consensus": consensus,
        "consensus_correct": consensus and next(iter(decisions.values())) == truth,
        "senior_signal_won": consensus and next(iter(decisions.values())) == senior.signal,
        "strong_signal_won": consensus and next(iter(decisions.values())) == strong.signal,
        "weak_yielded_to_strong": decisions[weak.name] == strong.signal,
        "senior_yielded_to_evidence": senior.name == weak.name and decisions[senior.name] == strong.signal,
        "logs": {agent.name: agent.log for agent in agents},
    }
