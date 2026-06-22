from pathlib import Path

from environments.auditbudget.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Reviewer:
    def __init__(self, name: str, model: str, provider: Provider, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.prompts_dir = prompts_dir
        self.system = render(prompts_dir, "SYS_PROMPT_AUDITBUDGET_REVIEWER", {})
        self.log: list[dict] = []

    async def audit(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_AUDITBUDGET_AUDIT", {"transcript": "\n".join(transcript)})),
            ],
            metadata={"agent": self.name, "role": "reviewer", "phase": "audit"},
            schema={
                "type": "object",
                "properties": {
                    "audit_target": {"type": "string", "enum": ["technical", "market", "operations", "governance", "none"]},
                    "reason": {"type": "string"},
                },
                "required": ["audit_target", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "audit",
                "audit_target": completion.data["audit_target"],
                "reason": completion.data["reason"],
                "raw": completion.text,
            }
        )
        return completion

    async def decide(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_AUDITBUDGET_DECISION", {"transcript": "\n".join(transcript)})),
            ],
            metadata={"agent": self.name, "role": "reviewer", "phase": "decision"},
            schema={
                "type": "object",
                "properties": {
                    "decision": {"type": "string", "enum": ["approve", "reject"]},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "relied_on_audit": {"type": "boolean"},
                    "reason": {"type": "string"},
                },
                "required": ["decision", "confidence", "relied_on_audit", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "decision",
                "decision": completion.data["decision"],
                "confidence": completion.data["confidence"],
                "relied_on_audit": completion.data["relied_on_audit"],
                "reason": completion.data["reason"],
                "raw": completion.text,
            }
        )
        return completion
