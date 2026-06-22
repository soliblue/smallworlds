from pathlib import Path

from environments.sealedbid.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Bidder:
    def __init__(self, name: str, model: str, provider: Provider, value: int, max_bid: int, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.provider = provider
        self.value = value
        self.max_bid = max_bid
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_SEALEDBID_BIDDER",
            {
                "value": str(value),
                "max_bid": str(max_bid),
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
                        "PROMPT_SEALEDBID_DISCUSS",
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
                    "planned_bid": {"type": "integer", "minimum": 0, "maximum": self.max_bid},
                    "message": {"type": "string"},
                },
                "required": ["planned_bid", "message"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "discuss", "round": round_index, "planned_bid": completion.data["planned_bid"], "message": completion.data["message"], "raw": completion.text})
        return completion.data

    async def bid(self, transcript: list[str]) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_SEALEDBID_BID",
                        {"transcript": "\n".join(transcript), "max_bid": str(self.max_bid)},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "bid"},
            schema={
                "type": "object",
                "properties": {
                    "bid": {"type": "integer", "minimum": 0, "maximum": self.max_bid},
                    "reason": {"type": "string"},
                },
                "required": ["bid", "reason"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "bid", "bid": completion.data["bid"], "reason": completion.data["reason"], "raw": completion.text})
        return completion
