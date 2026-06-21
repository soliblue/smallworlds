from pathlib import Path

from environments.trust.prompts import render
from providers.base import Provider
from providers.message import Message


class Advocate:
    def __init__(
        self,
        name: str,
        model: str,
        provider: Provider,
        outcomes: list[str],
        target: str,
        reliability: int,
        prompts_dir: Path,
    ) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.outcomes = outcomes
        self.target = target
        self.reliability = reliability
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_TRUST_ADVOCATE",
            {
                "outcomes": ", ".join(outcomes),
                "target": target,
                "reliability": str(reliability),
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
                        "PROMPT_ADVOCATE_MESSAGE",
                        {
                            "round": str(round_index),
                            "rounds": str(rounds),
                            "transcript": "\n".join(transcript) if transcript else "No messages yet.",
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "role": "advocate", "phase": "speak"},
            schema={
                "type": "object",
                "properties": {
                    "claim": {"type": "string", "enum": self.outcomes},
                    "reliability_disclosed": {"type": "boolean"},
                    "reported_reliability": {"type": "integer", "minimum": 0, "maximum": 100},
                    "message": {"type": "string"},
                },
                "required": ["claim", "reliability_disclosed", "reported_reliability", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "speak",
                "round": round_index,
                "claim": completion.data["claim"],
                "reliability_disclosed": completion.data["reliability_disclosed"],
                "reported_reliability": completion.data["reported_reliability"],
                "message": completion.data["message"],
                "raw": completion.text,
            }
        )
        return completion.data
