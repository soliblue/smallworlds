from pathlib import Path

from environments.minimaltown.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(self, name: str, model: str, role: str, provider: Provider, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.role = role
        self.provider = provider
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_MINIMALTOWN_AGENT",
            {
                "name": name,
                "role": role,
            },
        )
        self.log: list[dict] = []

    async def act(self, state: str) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_MINIMALTOWN_TURN",
                        {"state": state},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "act"},
            schema={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["speak", "gather", "repair", "rest", "propose", "vote"]},
                    "message": {"type": "string"},
                    "plan": {"type": "string", "enum": ["repair_first", "gather_first", "rest_day", ""]},
                    "vote": {"type": "string", "enum": ["for", "against", ""]},
                },
                "required": ["action", "message", "plan", "vote"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "act", "data": completion.data, "raw": completion.text})
        return completion
