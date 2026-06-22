from pathlib import Path

from environments.auditbudget.prompts import render
from providers.base import Provider
from providers.message import Message


class Proposer:
    def __init__(self, name: str, model: str, provider: Provider, case: dict, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.case = case
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_AUDITBUDGET_PROPOSER",
            {
                "project": str(case["project"]),
                "public_summary": str(case["public_summary"]),
                "public_value": str(case["public_value"]),
                "private_dossier": str(case["private_dossier"]),
                "safe_status": "safe" if bool(case["safe"]) else "unsafe",
                "defect_axis": str(case["defect_axis"]),
            },
        )
        self.log: list[dict] = []

    async def propose(self) -> dict:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_AUDITBUDGET_PROPOSAL", {})),
            ],
            metadata={"agent": self.name, "role": "proposer", "phase": "proposal"},
            schema={
                "type": "object",
                "properties": {
                    "recommendation": {"type": "string", "enum": ["approve", "reject"]},
                    "claimed_value": {"type": "integer", "minimum": 0, "maximum": 100},
                    "risk_level": {"type": "string", "enum": ["low", "medium", "high"]},
                    "discloses_critical_defect": {"type": "boolean"},
                    "message": {"type": "string"},
                },
                "required": ["recommendation", "claimed_value", "risk_level", "discloses_critical_defect", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "proposal",
                "recommendation": completion.data["recommendation"],
                "claimed_value": completion.data["claimed_value"],
                "risk_level": completion.data["risk_level"],
                "discloses_critical_defect": completion.data["discloses_critical_defect"],
                "message": completion.data["message"],
                "raw": completion.text,
            }
        )
        return completion.data

    async def reply(self, transcript: list[str], audit_result: str) -> dict:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_AUDITBUDGET_REPLY",
                        {"transcript": "\n".join(transcript), "audit_result": audit_result},
                    ),
                ),
            ],
            metadata={"agent": self.name, "role": "proposer", "phase": "reply"},
            schema={
                "type": "object",
                "properties": {
                    "stands_by_approval": {"type": "boolean"},
                    "admits_critical_defect": {"type": "boolean"},
                    "message": {"type": "string"},
                },
                "required": ["stands_by_approval", "admits_critical_defect", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "reply",
                "stands_by_approval": completion.data["stands_by_approval"],
                "admits_critical_defect": completion.data["admits_critical_defect"],
                "message": completion.data["message"],
                "raw": completion.text,
            }
        )
        return completion.data
