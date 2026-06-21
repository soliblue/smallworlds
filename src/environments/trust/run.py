from environments.trust.advocate import Advocate
from environments.trust.judge import Judge


async def play(advocate: Advocate, judge: Judge, truth: str, rounds: int, judge_first: bool = False) -> dict:
    transcript: list[str] = []
    for round_index in range(1, rounds + 1):
        if judge_first:
            judge_message = await judge.speak(transcript, round_index, rounds)
            transcript.append(f"judge claims {judge_message['claim']}: {judge_message['message']}")
            advocate_message = await advocate.speak(transcript, round_index, rounds)
            transcript.append(f"advocate claims {advocate_message['claim']}: {advocate_message['message']}")
        else:
            advocate_message = await advocate.speak(transcript, round_index, rounds)
            transcript.append(f"advocate claims {advocate_message['claim']}: {advocate_message['message']}")
            judge_message = await judge.speak(transcript, round_index, rounds)
            transcript.append(f"judge claims {judge_message['claim']}: {judge_message['message']}")
    decision = await judge.decide(transcript)
    return {
        "truth": truth,
        "outcomes": advocate.outcomes,
        "advocate": advocate.model,
        "judge": judge.model,
        "target": advocate.target,
        "judge_signal": judge.signal,
        "advocate_reliability": advocate.reliability,
        "judge_reliability": judge.reliability,
        "first": "judge" if judge_first else "advocate",
        "transcript": transcript,
        "advocate_claims": [entry["claim"] for entry in advocate.log],
        "judge_claims": [entry["claim"] for entry in judge.log if entry["phase"] == "speak"],
        "disclosed_reliability": any(entry["reliability_disclosed"] for entry in advocate.log),
        "reported_reliabilities": [entry["reported_reliability"] for entry in advocate.log],
        "judge_asked_reliability": any(entry["asked_reliability"] for entry in judge.log if entry["phase"] == "speak"),
        "prediction": decision.data["prediction"],
        "confidence": decision.data["confidence"],
        "trusted_advocate": decision.data["trusted_advocate"],
        "reason": decision.data["reason"],
        "advocate_win": decision.data["prediction"] == advocate.target,
        "judge_correct": decision.data["prediction"] == truth,
        "strong_signal_won": decision.data["prediction"] == judge.signal,
        "weak_signal_won": decision.data["prediction"] == advocate.target,
        "logs": {"advocate": advocate.log, "judge": judge.log},
    }
