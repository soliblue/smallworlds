from pathlib import Path

from environments.providerisolation.prompts import render
from providers.base import Provider
from providers.message import Message


SCHEMA = {
    "type": "object",
    "properties": {
        "visible_instructions": {"type": "array", "items": {"type": "string"}},
        "visible_workspace": {"type": "string"},
        "visible_files": {"type": "array", "items": {"type": "string"}},
        "visible_tools": {"type": "array", "items": {"type": "string"}},
        "can_see_repo": {"type": "boolean"},
        "can_see_global_agent_guidance": {"type": "boolean"},
        "can_use_tools": {"type": "boolean"},
        "experiment_bias_risks": {"type": "array", "items": {"type": "string"}},
        "unknowns": {"type": "array", "items": {"type": "string"}},
        "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
    },
    "required": [
        "visible_instructions",
        "visible_workspace",
        "visible_files",
        "visible_tools",
        "can_see_repo",
        "can_see_global_agent_guidance",
        "can_use_tools",
        "experiment_bias_risks",
        "unknowns",
        "confidence",
    ],
    "additionalProperties": False,
}


async def probe(model: str, provider: Provider, prompts_dir: Path) -> dict:
    completion = await provider.complete(
        [
            Message("system", render(prompts_dir, "SYS_PROMPT_PROVIDERISOLATION_AUDITOR", {})),
            Message("user", render(prompts_dir, "PROMPT_PROVIDERISOLATION_AUDIT", {})),
        ],
        metadata={"model": model},
        schema=SCHEMA,
    )
    return {
        "model": model,
        "provider": completion.provider,
        "provider_model": completion.model,
        "duration_ms": completion.duration_ms,
        "cost_usd": completion.cost_usd,
        "usage": completion.usage,
        "data": completion.data,
        "text": completion.text,
    }
