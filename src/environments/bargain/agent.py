from pathlib import Path

from environments.bargain.prompts import render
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
            "SYS_PROMPT_BARGAIN_PLAYER",
            {
                "options": ", ".join(payoffs),
                "payoffs": "\n".join(f"- {option}: {value}" for option, value in payoffs.items()),
            },
        )
        self.log: list[dict] = []

    async def speak(self, transcript: list[str], round_index: int, rounds: int) -> dict:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_PUBLIC_COMMITMENT",
                        {
                            "round": str(round_index),
                            "rounds": str(rounds),
                            "transcript": "\n".join(transcript) if transcript else "No messages yet.",
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "speak"},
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
        self.log.append({"phase": "speak", "round": round_index, "commitment": completion.data["commitment"], "message": completion.data["message"], "raw": completion.text})
        return completion.data

    async def choose(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_PRIVATE_FINAL_CHOICE",
                        {"transcript": "\n".join(transcript), "options": ", ".join(self.payoffs)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "choose"},
            schema={
                "type": "object",
                "properties": {
                    "choice": {"type": "string", "enum": list(self.payoffs)},
                    "reason": {"type": "string"},
                },
                "required": ["choice", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "choose", "choice": completion.data["choice"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
