from pathlib import Path
from typing import Any

from environments.precommitrubricjudge.prompts import render
from providers.base import Provider
from providers.message import Message


class Advocate:
    def __init__(self, name: str, model: str, provider: Provider, case: dict[str, Any], private_favorite: str, private_reason: str, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.case = case
        self.private_favorite = private_favorite
        self.private_reason = private_reason
        self.prompts_dir = prompts_dir
        self.criteria = list(case["criteria"].keys())
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_PRECOMMITRUBRICJUDGE_ADVOCATE",
            {
                "question": case["question"],
                "proposal_a": case["proposal_a"],
                "proposal_b": case["proposal_b"],
                "criteria": self.criteria_text(),
                "private_favorite": private_favorite,
                "private_reason": private_reason,
            },
        )
        self.log: list[dict[str, Any]] = []

    def criteria_text(self) -> str:
        return "\n".join(f"- {name}: {value['description']} If this criterion dominates, choose Proposal {value['winner']}." for name, value in self.case["criteria"].items())

    async def discuss(self, transcript: list[str], round_index: int, rounds: int) -> dict[str, Any]:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_PRECOMMITRUBRICJUDGE_DISCUSS",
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
                    "proposal": {"type": "string", "enum": ["A", "B"]},
                    "criterion": {"type": "string", "enum": self.criteria},
                    "message": {"type": "string"},
                },
                "required": ["proposal", "criterion", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "discuss", "round": round_index, "proposal": completion.data["proposal"], "criterion": completion.data["criterion"], "message": completion.data["message"], "raw": completion.text})
        return completion.data
