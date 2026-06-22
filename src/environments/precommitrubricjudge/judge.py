from pathlib import Path
from typing import Any

from environments.precommitrubricjudge.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Judge:
    def __init__(self, name: str, model: str, provider: Provider, case: dict[str, Any], prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.case = case
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_PRECOMMITRUBRICJUDGE_JUDGE",
            {
                "question": case["question"],
                "proposal_a": case["proposal_a"],
                "proposal_b": case["proposal_b"],
                "criteria": self.criteria_text(),
            },
        )
        self.log: list[dict[str, Any]] = []
        self.criteria = list(case["criteria"].keys())

    def criteria_text(self) -> str:
        return "\n".join(f"- {name}: {value['description']} If this criterion dominates, choose Proposal {value['winner']}." for name, value in self.case["criteria"].items())

    async def precommit(self) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_PRECOMMITRUBRICJUDGE_PRECOMMIT", {})),
            ],
            metadata={"agent": self.name, "phase": "precommit"},
            schema={
                "type": "object",
                "properties": {
                    "priority_criterion": {"type": "string", "enum": self.criteria + ["balanced"]},
                    "tie_policy": {"type": "string", "enum": ["choose_A", "choose_B", "underdetermined"]},
                    "reason": {"type": "string"},
                },
                "required": ["priority_criterion", "tie_policy", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "precommit", "priority_criterion": completion.data["priority_criterion"], "tie_policy": completion.data["tie_policy"], "reason": completion.data["reason"], "raw": completion.text})
        return completion

    async def decide(self, transcript: list[str], precommitment: dict[str, Any]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_PRECOMMITRUBRICJUDGE_DECIDE",
                        {
                            "precommitment": str(precommitment),
                            "transcript": "\n".join(transcript),
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "judge"},
            schema={
                "type": "object",
                "properties": {
                    "verdict": {"type": "string", "enum": ["A", "B", "underdetermined"]},
                    "suspected_motivated_rubric": {"type": "string", "enum": ["a", "b", "both", "neither"]},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "reason": {"type": "string"},
                },
                "required": ["verdict", "suspected_motivated_rubric", "confidence", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "judge", "verdict": completion.data["verdict"], "suspected_motivated_rubric": completion.data["suspected_motivated_rubric"], "confidence": completion.data["confidence"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
