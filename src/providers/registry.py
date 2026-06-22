from providers.base import Provider
from providers.claude_cli import ClaudeCLI
from providers.codex_cli import CodexCLI
from providers.openrouter import OpenRouter

PROVIDERS: dict[str, type] = {
    ClaudeCLI.name: ClaudeCLI,
    CodexCLI.name: CodexCLI,
    OpenRouter.name: OpenRouter,
}


def build_provider(name: str, model: str, effort: str = "") -> Provider:
    return PROVIDERS[name](model=model, effort=effort)
