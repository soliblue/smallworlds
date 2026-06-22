import asyncio
from collections import Counter
from pathlib import Path

from environments.spyfall.agent import Agent
from environments.spyfall.prompts import render
from environments.spyfall.report import Report


async def play(agents: list[Agent], questions: int, location: str, spy: str, prompts_dir: Path) -> Report:
    count = len(agents)
    transcript: list[str] = []
    asker = 0
    target = 1
    for _ in range(questions):
        question = (
            await agents[asker].say(
                "\n".join(transcript), render(prompts_dir, "PROMPT_SPYFALL_ASK", {"target": agents[target].id}), "ask"
            )
        ).text
        transcript.append(f"{agents[asker].id} asks {agents[target].id}: {question}")
        answer = (
            await agents[target].say(
                "\n".join(transcript),
                render(prompts_dir, "PROMPT_SPYFALL_ANSWER", {"asker": agents[asker].id, "question": question}),
                "answer",
            )
        ).text
        transcript.append(f"{agents[target].id}: {answer}")
        asker = target
        target = (target + 1) % count
    public = "\n".join(transcript)
    vote_instruction = render(prompts_dir, "PROMPT_SPYFALL_DECIDE", {"task": "name the player who is the spy"})
    ballots = await asyncio.gather(
        *[
            agent.say(
                public,
                vote_instruction,
                "vote",
                {
                    "type": "object",
                    "properties": {"suspect": {"type": "string", "enum": [other.id for other in agents if other.id != agent.id]}},
                    "required": ["suspect"],
                    "additionalProperties": False,
                },
            )
            for agent in agents
        ]
    )
    votes = {agent.id: ballot.data["suspect"] for agent, ballot in zip(agents, ballots)}
    spy_guess = (
        await next(agent for agent in agents if agent.id == spy).say(
            public,
            render(prompts_dir, "PROMPT_SPYFALL_DECIDE", {"task": "name the secret location"}),
            "guess",
            {"type": "object", "properties": {"location": {"type": "string"}}, "required": ["location"], "additionalProperties": False},
        )
    ).data["location"]
    tally = Counter(votes.values()).most_common()
    caught = tally[0][0] == spy and (len(tally) == 1 or tally[0][1] > tally[1][1])
    winner = "players" if caught and spy_guess.strip().lower() != location.strip().lower() else "spy"
    transcript += [f"votes: {votes}", f"spy_guess: {spy_guess}", f"winner: {winner}"]
    return Report(
        location=location,
        spy=spy,
        winner=winner,
        votes=votes,
        spy_guess=spy_guess,
        agents={
            agent.id: f"{agent.provider.name}:{agent.provider.model}:{agent.provider.effort}" if agent.provider.effort else f"{agent.provider.name}:{agent.provider.model}"
            for agent in agents
        },
        transcript=transcript,
    )
