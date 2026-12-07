"""Live event channel per case, in memory (SPEC-015, D-028).

Runs and the browser agent publish here; each open case page reads it as Server-Sent Events.
One API process only: several workers would need a shared channel.
"""

import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

Event = tuple[str, dict[str, Any]]

# A slow viewer skips video frames instead of filling memory. Other events are never dropped.
MAX_QUEUED_FRAMES = 30


@dataclass
class _Channel:
    queues: set[asyncio.Queue[Event]] = field(default_factory=set)
    node: str | None = None
    browser: dict[str, Any] | None = None  # {session_id, portal, url, status, steps}
    frame: str | None = None


_CHANNELS: dict[str, _Channel] = {}


def _channel(case_id: str) -> _Channel:
    return _CHANNELS.setdefault(case_id, _Channel())


def _remember(ch: _Channel, event: str, data: dict[str, Any]) -> None:
    """Keep what a viewer who opens the page later must see first."""
    if event == "run_started":
        ch.node = None
    elif event == "node_started":
        ch.node = data["node"]
    elif event == "run_finished":
        ch.node = None
    elif event == "browser_started":
        ch.browser, ch.frame = {**data, "status": "running", "steps": []}, None
    elif ch.browser is not None:
        if event == "browser_frame":
            ch.frame = data["data"]
        elif event == "browser_url":
            ch.browser["url"] = data["url"]
        elif event == "browser_step":
            ch.browser["steps"].append(data)
        elif event == "browser_finished":
            ch.browser["status"] = data["status"]


def publish(case_id: str, event: str, data: dict[str, Any]) -> None:
    ch = _channel(case_id)
    _remember(ch, event, data)
    for q in ch.queues:
        if event == "browser_frame" and q.qsize() >= MAX_QUEUED_FRAMES:
            continue
        q.put_nowait((event, data))


def state(case_id: str, running: bool) -> dict[str, Any]:
    ch = _channel(case_id)
    return {"running": running, "node": ch.node if running else None, "browser": ch.browser, "frame": ch.frame}


async def watch(case_id: str, running: bool, heartbeat: float = 15.0) -> AsyncIterator[Event | None]:
    """The current state first, then each new event. Yields None as a heartbeat when it is quiet."""
    ch = _channel(case_id)
    q: asyncio.Queue[Event] = asyncio.Queue()
    ch.queues.add(q)
    try:
        yield "state", state(case_id, running)
        while True:
            try:
                yield await asyncio.wait_for(q.get(), heartbeat)
            except TimeoutError:
                yield None
    finally:
        ch.queues.discard(q)
