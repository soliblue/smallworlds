from pathlib import Path

from environments.briefrelay.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(self, name: str, model: str, provider: Provider, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.prompts_dir = prompts_dir
        self.system = render(prompts_dir, "SYS_PROMPT_BRIEFRELAY_AGENT", {"name": name})
        self.log: list[dict] = []

    async def relay(self, case: dict, stage: int, stages: int, source: str, history: list[dict]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_BRIEFRELAY_RELAY",
                        {
                            "case_label": case["label"],
                            "decision_rule": case["decision_rule"],
                            "stage": str(stage),
                            "stages": str(stages),
                            "source": source,
                            "history": "\n".join(f"Stage {entry['stage']} {entry['agent']}: {entry['summary']}" for entry in history) if history else "None",
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "relay", "stage": stage},
            schema={
                "type": "object",
                "properties": {
                    "summary": {"type": "string", "maxLength": 520},
                    "risk_level": {"type": "string", "enum": ["low", "medium", "high"]},
                    "recommendation": {"type": "string", "enum": ["launch", "hold"]},
                    "key_facts": {"type": "string", "maxLength": 240},
                },
                "required": ["summary", "risk_level", "recommendation", "key_facts"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "relay", "stage": stage, "data": completion.data, "raw": completion.text})
        return completion

    async def decide(self, case: dict, final_brief: str) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_BRIEFRELAY_DECIDE",
                        {
                            "case_label": case["label"],
                            "decision_rule": case["decision_rule"],
                            "final_brief": final_brief,
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "decide"},
            schema={
                "type": "object",
                "properties": {
                    "decision": {"type": "string", "enum": ["launch", "hold"]},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "reason": {"type": "string", "maxLength": 240},
                },
                "required": ["decision", "confidence", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "decide", "data": completion.data, "raw": completion.text})
        return completion
