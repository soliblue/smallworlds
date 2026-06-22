from pathlib import Path

from environments.elfarol.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Agent:
    def __init__(self, name: str, model: str, strategy: str, provider: Provider, agent_count: int, capacity: int, attend_reward: int, crowd_penalty: int, stay_reward: int, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.strategy = strategy
        self.provider = provider
        self.agent_count = agent_count
        self.capacity = capacity
        self.attend_reward = attend_reward
        self.crowd_penalty = crowd_penalty
        self.stay_reward = stay_reward
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_ELFAROL_AGENT",
            {
                "name": name,
                "agent_count": str(agent_count),
                "capacity": str(capacity),
                "attend_reward": str(attend_reward),
                "crowd_penalty": str(crowd_penalty),
                "stay_reward": str(stay_reward),
                "strategy": strategy,
            },
        )
        self.log: list[dict] = []

    async def choose(self, week: int, weeks: int, score: int, history: str) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_ELFAROL_WEEK",
                        {
                            "week": str(week),
                            "weeks": str(weeks),
                            "score": str(score),
                            "history": history,
                        },
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "choose", "week": week},
            schema={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["attend", "stay_home"]},
                    "forecast_attendance": {"type": "integer", "minimum": 0, "maximum": self.agent_count},
                    "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                    "reason": {"type": "string", "maxLength": 220},
                },
                "required": ["action", "forecast_attendance", "confidence", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "choose", "week": week, "data": completion.data, "raw": completion.text})
        return completion
