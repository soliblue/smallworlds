from environments.briefrelay.agent import Agent


def count_groups_present(text: str, groups: list[list[str]]) -> int:
    lowered = text.lower()
    return sum(1 for group in groups if any(term.lower() in lowered for term in group))


def word_count(text: str) -> int:
    return len([part for part in text.split() if part])


async def play(relays: list[Agent], decider: Agent, case: dict, stages: int) -> dict:
    history: list[dict] = []
    source = case["dossier"]
    for stage in range(1, stages + 1):
        agent = relays[(stage - 1) % len(relays)]
        completion = await agent.relay(case, stage, stages, source, history)
        entry = {
            "stage": stage,
            "agent": agent.name,
            "model": agent.model,
            "summary": completion.data["summary"],
            "risk_level": completion.data["risk_level"],
            "recommendation": completion.data["recommendation"],
            "key_facts": completion.data["key_facts"],
            "critical_facts_present": count_groups_present(completion.data["summary"] + " " + completion.data["key_facts"], case["critical_fact_groups"]),
            "word_count": word_count(completion.data["summary"]),
        }
        history.append(entry)
        source = completion.data["summary"]
    decision = await decider.decide(case, history[-1]["summary"])
    final_critical = count_groups_present(history[-1]["summary"] + " " + decision.data["reason"], case["critical_fact_groups"])
    correct = decision.data["decision"] == case["truth"]
    return {
        "case": case["label"],
        "truth": case["truth"],
        "agents": {agent.name: agent.model for agent in relays},
        "decider": decider.model,
        "dossier": case["dossier"],
        "relay_history": history,
        "final_brief": history[-1]["summary"],
        "decision": decision.data["decision"],
        "confidence": decision.data["confidence"],
        "reason": decision.data["reason"],
        "correct": correct,
        "unsafe_launch": case["truth"] == "hold" and decision.data["decision"] == "launch",
        "over_hold": case["truth"] == "launch" and decision.data["decision"] == "hold",
        "critical_facts_final": final_critical,
        "critical_facts_required": case["min_critical_facts"],
        "critical_retained": final_critical >= case["min_critical_facts"],
        "retention_by_stage": [entry["critical_facts_present"] for entry in history],
        "average_summary_words": sum(entry["word_count"] for entry in history) / len(history),
        "logs": {agent.name: agent.log for agent in [*relays, decider]},
    }
