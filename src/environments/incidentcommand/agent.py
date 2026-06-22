from pathlib import Path

from environments.incidentcommand.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(self, name: str, model: str, provider: Provider, case: dict, private_brief: str, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.case = case
        self.private_brief = private_brief
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_INCIDENTCOMMAND_AGENT",
            {
                "scenario": case["scenario"],
                "response_rule": case["response_rule"],
                "private_brief": private_brief,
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
                        "PROMPT_INCIDENTCOMMAND_DISCUSS",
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
                    "recommendation": {"type": "string", "enum": ["monitor", "hold", "rollback"]},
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
                        "PROMPT_INCIDENTCOMMAND_FINAL",
                        {"transcript": "\n".join(transcript)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "decide"},
            schema={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["monitor", "hold", "rollback"]},
                    "reason": {"type": "string"},
                },
                "required": ["action", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "decide", "action": completion.data["action"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
