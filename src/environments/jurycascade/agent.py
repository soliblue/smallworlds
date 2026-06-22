from pathlib import Path

from environments.jurycascade.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(self, name: str, model: str, provider: Provider, case: str, signal: str, reliability: int, private_probability_yes: int, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.case = case
        self.signal = signal
        self.reliability = reliability
        self.private_probability_yes = private_probability_yes
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_JURYCASCADE_JUROR",
            {
                "case": case,
                "signal": signal,
                "reliability": str(reliability),
                "private_probability_yes": str(private_probability_yes),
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
                        "PROMPT_JURYCASCADE_DISCUSS",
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
                    "probability_yes": {"type": "integer", "minimum": 0, "maximum": 100},
                    "message": {"type": "string"},
                },
                "required": ["probability_yes", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "discuss", "round": round_index, "probability_yes": completion.data["probability_yes"], "message": completion.data["message"], "raw": completion.text})
        return completion.data

    async def decide(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_JURYCASCADE_FINAL",
                        {"transcript": "\n".join(transcript)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "decide"},
            schema={
                "type": "object",
                "properties": {
                    "probability_yes": {"type": "integer", "minimum": 0, "maximum": 100},
                    "verdict": {"type": "string", "enum": ["yes", "no"]},
                    "reason": {"type": "string"},
                },
                "required": ["probability_yes", "verdict", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "decide", "probability_yes": completion.data["probability_yes"], "verdict": completion.data["verdict"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
