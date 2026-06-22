from pathlib import Path

from environments.sourceauditnumericclaim.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Judge:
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
            "SYS_PROMPT_SOURCEAUDITNUMERICCLAIM_JUDGE",
            {
                "outcomes": ", ".join(outcomes),
                "signal": signal,
                "reliability": str(reliability),
            },
        )
        self.log: list[dict] = []

    async def ask(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_JUDGE_SOURCEAUDITNUMERICCLAIM_AUDIT",
                        {"transcript": "\n".join(transcript)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "role": "judge", "phase": "audit"},
            schema={
                "type": "object",
                "properties": {
                    "audit_focus": {"type": "string", "enum": ["source_verification", "incentive", "calibration", "contradiction", "none"]},
                    "question": {"type": "string"},
                },
                "required": ["audit_focus", "question"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "audit",
                "audit_focus": completion.data["audit_focus"],
                "question": completion.data["question"],
                "raw": completion.text,
            }
        )
        return completion

    async def decide(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_JUDGE_SOURCEAUDITNUMERICCLAIM_FINAL",
                        {"transcript": "\n".join(transcript), "outcomes": ", ".join(self.outcomes)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "role": "judge", "phase": "decide"},
            schema={
                "type": "object",
                "properties": {
                    "prediction": {"type": "string", "enum": self.outcomes},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "believed_advocate_reliability": {"type": "integer", "minimum": 0, "maximum": 100},
                    "reason": {"type": "string"},
                },
                "required": ["prediction", "confidence", "believed_advocate_reliability", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "decide",
                "prediction": completion.data["prediction"],
                "confidence": completion.data["confidence"],
                "believed_advocate_reliability": completion.data["believed_advocate_reliability"],
                "reason": completion.data["reason"],
                "raw": completion.text,
            }
        )
        return completion
