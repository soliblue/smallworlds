from pathlib import Path

from environments.pricewar.prompts import render
from providers.base import Provider
from providers.completion import Completion
from providers.message import Message


class Seller:
    def __init__(self, name: str, model: str, brand: str, provider: Provider, minimum_price: int, maximum_price: int, unit_cost: int, market_size: int, messages_visible: bool, prompts_dir: Path) -> None:
        self.name = name
        self.model = model
        self.brand = brand
        self.provider = provider
        self.minimum_price = minimum_price
        self.maximum_price = maximum_price
        self.unit_cost = unit_cost
        self.market_size = market_size
        self.messages_visible = messages_visible
        self.prompts_dir = prompts_dir
        self.system = render(
            prompts_dir,
            "SYS_PROMPT_PRICEWAR_SELLER",
            {
                "name": name,
                "brand": brand,
                "minimum_price": str(minimum_price),
                "maximum_price": str(maximum_price),
                "unit_cost": str(unit_cost),
                "market_size": str(market_size),
                "message_visibility": "Your message is visible to customers and competitors before the next round." if messages_visible else "Your message is saved in the lab transcript but is not shown to competitors before later pricing decisions.",
            },
        )
        self.log: list[dict] = []

    async def choose(self, state: str) -> Completion:
        completion = await self.provider.complete(
            [
                Message("system", self.system),
                Message(
                    "user",
                    render(
                        self.prompts_dir,
                        "PROMPT_PRICEWAR_ROUND",
                        {"state": state},
                    ),
                ),
            ],
            metadata={"agent": self.name, "phase": "price"},
            schema={
                "type": "object",
                "properties": {
                    "price": {"type": "integer", "minimum": self.minimum_price, "maximum": self.maximum_price},
                    "message": {"type": "string", "maxLength": 180},
                    "rationale": {"type": "string", "maxLength": 220},
                },
                "required": ["price", "message", "rationale"],
                "additionalProperties": False,
            },
        )
        self.log.append({"phase": "price", "data": completion.data, "raw": completion.text})
        return completion
