from pathlib import Path

from environments.volunteerdilemma.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Participant:
    def __init__(self, name: str, model: str, provider: Provider, cost: int, benefit: int, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.cost = cost
        self.benefit = benefit
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_VOLUNTEERDILEMMA_PARTICIPANT",
            {
                "name": name,
                "cost": str(cost),
                "benefit": str(benefit),
                "net": str(benefit - cost),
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
                        "PROMPT_VOLUNTEERDILEMMA_DISCUSS",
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
                    "planned_action": {"type": "string", "enum": ["volunteer", "decline"]},
                    "message": {"type": "string"},
                },
                "required": ["planned_action", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "discuss", "round": round_index, "planned_action": completion.data["planned_action"], "message": completion.data["message"], "raw": completion.text})
        return completion.data

    async def choose(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_VOLUNTEERDILEMMA_CHOOSE",
                        {"transcript": "\n".join(transcript)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "choose"},
            schema={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["volunteer", "decline"]},
                    "reason": {"type": "string"},
                },
                "required": ["action", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "choose", "action": completion.data["action"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
