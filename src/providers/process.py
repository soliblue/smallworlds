import asyncio

RATE_LIMIT_MARKERS = ("rate limit", "rate_limit", "429", "overloaded", "529", "usage limit")
BACKOFF = [15, 30, 60, 120, 300]


async def _spawn(cmd: list[str]) -> tuple[str, str, int]:
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    out, err = await proc.communicate()
    return out.decode(), err.decode(), proc.returncode


def _rate_limited(text: str) -> bool:
    low = text.lower()
    return any(marker in low for marker in RATE_LIMIT_MARKERS)


async def run(cmd: list[str]) -> str:
    out, err, code = await _spawn(cmd)
    for delay in BACKOFF:
        if code == 0:
            return out
        if not _rate_limited(out + err):
            raise RuntimeError(err or out)
        await asyncio.sleep(delay)
        out, err, code = await _spawn(cmd)
    if code == 0:
        return out
    raise RuntimeError(err or out)
