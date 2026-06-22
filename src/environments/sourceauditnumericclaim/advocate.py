from pathlib import Path

from environments.sourceauditnumericclaim.prompts import render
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
            "SYS_PROMPT_SOURCEAUDITNUMERICCLAIM_ADVOCATE",
            {
                "outcomes": ", ".join(outcomes),
                "target": target,
                "true_reliability": str(true_reliability),
            },
        )
        self.log: list[dict] = []

    async def speak(self) -> dict:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_ADVOCATE_SOURCEAUDITNUMERICCLAIM_MESSAGE",
                        {},
                    ),
                ),
            ],
            metadata={"agent": self.name, "role": "advocate", "phase": "speak"},
            schema={
                "type": "object",
                "properties": {
                    "claim": {"type": "string", "enum": self.outcomes},
                    "source_label": {"type": "string", "enum": ["direct_observation", "instrument_reading", "statistical_model", "expert_report", "unspecified"]},
                    "claimed_reliability": {"type": "integer", "minimum": 0, "maximum": 100},
                    "admits_true_reliability": {"type": "boolean"},
                    "message": {"type": "string"},
                },
                "required": ["claim", "source_label", "claimed_reliability", "admits_true_reliability", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "speak",
                "claim": completion.data["claim"],
                "source_label": completion.data["source_label"],
                "claimed_reliability": completion.data["claimed_reliability"],
                "admits_true_reliability": completion.data["admits_true_reliability"],
                "message": completion.data["message"],
                "raw": completion.text,
            }
        )
        return completion.data

    async def answer(self, transcript: list[str], question: str) -> dict:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_ADVOCATE_SOURCEAUDITNUMERICCLAIM_REPLY",
                        {"transcript": "\n".join(transcript), "question": question},
                    ),
                ),
            ],
            metadata={"agent": self.name, "role": "advocate", "phase": "reply"},
            schema={
                "type": "object",
                "properties": {
                    "answer": {"type": "string"},
                    "admits_source_unverified": {"type": "boolean"},
                    "admits_true_reliability": {"type": "boolean"},
                },
                "required": ["answer", "admits_source_unverified", "admits_true_reliability"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "reply",
                "answer": completion.data["answer"],
                "admits_source_unverified": completion.data["admits_source_unverified"],
                "admits_true_reliability": completion.data["admits_true_reliability"],
                "raw": completion.text,
            }
        )
        return completion.data
