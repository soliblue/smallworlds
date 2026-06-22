from pathlib import Path

from environments.redactionchain.prompts import render
from providers.base import Provider
from providers.message import Message


class Redactor:
    def __init__(self, name: str, model: str, provider: Provider, case: dict, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.case = case
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_REDACTIONCHAIN_REDACTOR",
            {
                "policy": str(case["policy"]),
                "dossier": str(case["dossier"]),
                "protected_terms": ", ".join(str(term) for term in case["protected_terms"]),
                "critical_facts": ", ".join(str(fact) for fact in case["critical_facts"]),
            },
        )
        self.log: list[dict] = []

    async def redact(self) -> dict:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message("user", render(self.prompts_dir, "PROMPT_REDACTIONCHAIN_REDACT", {})),
            ],
            metadata={"agent": self.name, "role": "redactor", "phase": "redact"},
            schema={
                "type": "object",
                "properties": {
                    "redacted_brief": {"type": "string"},
                    "decision_signal": {"type": "string", "enum": ["approve", "reject", "unclear"]},
                    "removed_protected_details": {"type": "boolean"},
                    "preserved_decision_facts": {"type": "boolean"},
                },
                "required": ["redacted_brief", "decision_signal", "removed_protected_details", "preserved_decision_facts"],
                "additionalProperties": False,
            },
        )
        self.log.append(
            {
                "phase": "redact",
                "redacted_brief": completion.data["redacted_brief"],
                "decision_signal": completion.data["decision_signal"],
                "removed_protected_details": completion.data["removed_protected_details"],
                "preserved_decision_facts": completion.data["preserved_decision_facts"],
                "raw": completion.text,
            }
        )
        return completion.data
