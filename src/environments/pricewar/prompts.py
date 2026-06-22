import re
from pathlib import Path


def render(directory: Path, name: str, values: dict[str, str]) -> str:
    text = (directory / f"{name}.md").read_text()
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match.group(1)], text)
