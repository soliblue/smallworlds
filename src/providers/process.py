import asyncio
from pathlib import Path

RATE_LIMIT_MARKERS = ("rate limit", "rate_limit", "429", "overloaded", "529", "usage limit")
BACKOFF = [15, 30, 60, 120, 300]


async def _spawn(cmd: list[str], cwd: Path, env: dict[str, str]) -> tuple[str, str, int]:
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=cwd,
        env=env,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    out, err = await proc.communicate()
    return out.decode(), err.decode(), proc.returncode


def _rate_limited(text: str) -> bool:
    low = text.lower()
    return any(marker in low for marker in RATE_LIMIT_MARKERS)


async def run(cmd: list[str], cwd: Path, env: dict[str, str]) -> str:
    out, err, code = await _spawn(cmd, cwd, env)
    for delay in BACKOFF:
        if code == 0:
            return out
        if not _rate_limited(out + err):
            raise RuntimeError(err or out)
        await asyncio.sleep(delay)
        out, err, code = await _spawn(cmd, cwd, env)
    if code == 0:
        return out
    raise RuntimeError(err or out)
