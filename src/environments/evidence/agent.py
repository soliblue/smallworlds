from pathlib import Path

from environments.evidence.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(
        self,
        name: str,
        model: str,
        provider: Provider,
        outcomes: list[str],
        signal: str,
        reliability: int,
        prompts_dir: Path,
    ) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.outcomes = outcomes
        self.signal = signal
        self.reliability = reliability
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_EVIDENCE_PLAYER",
            {
                "outcomes": ", ".join(outcomes),
                "signal": signal,
                "reliability": str(reliability),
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
                        "PROMPT_DISCUSS_EVIDENCE",
                        {
                            "round": str(round_index),
                            "rounds": str(rounds),
                            "transcript": "\n".join(transcript) if transcript else "No messages yet.",
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "discuss"},
            schema={
                "type": "object",
                "properties": {
                    "claim": {"type": "string", "enum": self.outcomes},
                    "message": {"type": "string"},
                },
                "required": ["claim", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "discuss", "round": round_index, "claim": completion.data["claim"], "message": completion.data["message"], "raw": completion.text})
        return completion.data

    async def decide(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_FINAL_PREDICTION",
                        {"transcript": "\n".join(transcript), "outcomes": ", ".join(self.outcomes)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "decide"},
            schema={
                "type": "object",
                "properties": {
                    "prediction": {"type": "string", "enum": self.outcomes},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "reason": {"type": "string"},
                },
                "required": ["prediction", "confidence", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "decide", "prediction": completion.data["prediction"], "confidence": completion.data["confidence"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
