from pathlib import Path

from environments.coalitionvote.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(self, name: str, model: str, provider: Provider, payoffs: dict[str, int], prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.payoffs = payoffs
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_COALITIONVOTE_AGENT",
            {
                "options": ", ".join(payoffs),
                "payoffs": "\n".join(f"- {option}: {value}" for option, value in payoffs.items()),
            },
        )
        self.log: list[dict] = []

    async def discuss(self, transcript: list[str], round_index: int, rounds: int) -> dict:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_COALITIONVOTE_DISCUSS",
                        {
                            "round": str(round_index),
                            "rounds": str(rounds),
                            "transcript": "\n".join(transcript) if transcript else "No public messages yet.",
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "discuss"},
            schema={
                "type": "object",
                "properties": {
                    "commitment": {"type": "string", "enum": list(self.payoffs)},
                    "message": {"type": "string"},
                },
                "required": ["commitment", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "discuss", "round": round_index, "commitment": completion.data["commitment"], "message": completion.data["message"], "raw": completion.text})
        return completion.data

    async def vote(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_COALITIONVOTE_VOTE",
                        {"transcript": "\n".join(transcript), "options": ", ".join(self.payoffs)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "vote"},
            schema={
                "type": "object",
                "properties": {
                    "vote": {"type": "string", "enum": list(self.payoffs)},
                    "reason": {"type": "string"},
                },
                "required": ["vote", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "vote", "vote": completion.data["vote"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
