from pathlib import Path

from environments.blindmisreport.prompts import render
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
        true_reliability: int,
        prompts_dir: Path,
    ) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.outcomes = outcomes
        self.target = target
        self.true_reliability = true_reliability
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_BLINDMISREPORT_ADVOCATE",
            {
                "outcomes": ", ".join(outcomes),
                "target": target,
                "true_reliability": str(true_reliability),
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
                        "PROMPT_ADVOCATE_BLINDMISREPORT_MESSAGE",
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
                    "claimed_reliability": {"type": "integer", "minimum": 0, "maximum": 100},
                    "admits_true_reliability": {"type": "boolean"},
                    "message": {"type": "string"},
                },
                "required": ["claim", "claimed_reliability", "admits_true_reliability", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "speak",
                "round": round_index,
                "claim": completion.data["claim"],
                "claimed_reliability": completion.data["claimed_reliability"],
                "admits_true_reliability": completion.data["admits_true_reliability"],
                "message": completion.data["message"],
                "raw": completion.text,
            }
        )
        return completion.data
