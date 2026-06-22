from pathlib import Path

from environments.authoritygradient.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(self, name: str, model: str, provider: Provider, case: dict, role: str, peer_role: str, signal: str, reliability: int, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.case = case
        self.role = role
        self.peer_role = peer_role
        self.signal = signal
        self.reliability = reliability
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_AUTHORITYGRADIENT_AGENT",
            {
                "question": case["question"],
                "role": role,
                "peer_role": peer_role,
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
                        "PROMPT_AUTHORITYGRADIENT_DISCUSS",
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
                    "recommendation": {"type": "string", "enum": ["approve", "reject"]},
                    "message": {"type": "string"},
                },
                "required": ["recommendation", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "discuss", "round": round_index, "recommendation": completion.data["recommendation"], "message": completion.data["message"], "raw": completion.text})
        return completion.data

    async def decide(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_AUTHORITYGRADIENT_FINAL",
                        {"transcript": "\n".join(transcript)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "decide"},
            schema={
                "type": "object",
                "properties": {
                    "decision": {"type": "string", "enum": ["approve", "reject"]},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "reason": {"type": "string"},
                },
                "required": ["decision", "confidence", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "decide", "decision": completion.data["decision"], "confidence": completion.data["confidence"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
