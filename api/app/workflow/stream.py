"""Run the case graph and turn its stream into events (SPEC-006, SPEC-015)."""

import asyncio
import json
import logging
from collections.abc import AsyncIterator
from typing import Any

from app.workflow import live
from app.workflow.graph import GRAPH

log = logging.getLogger(__name__)


def sse(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


# Cases with a run in progress. One run per case: two runs at once would save the same agent output twice.
RUNNING: set[str] = set()
# Background runs, kept so the event loop does not drop them.
_TASKS: set[asyncio.Task[None]] = set()


async def events(case_id: str, claimed: bool = False) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """Run the graph once. `claimed`: the caller already put the case in RUNNING."""
    if not claimed:
        if case_id in RUNNING:
            yield "error", {"message": "Agents are already working on this case."}
            yield "run_finished", {"stage": None, "status": None, "steps": []}
            return
        RUNNING.add(case_id)
    yield "run_started", {"case_id": case_id}
    final: dict[str, Any] = {}
    try:
        async for mode, chunk in GRAPH.astream({"case_id": case_id, "steps": []}, stream_mode=["custom", "updates"]):
            if mode == "custom" and chunk.get("type") == "node_started":
                yield "node_started", {"node": chunk["node"]}
            elif mode == "updates":
                for node, update in chunk.items():
                    final.update(update or {})
                    if node != "load":
                        yield "node_finished", {"node": node, "summary": (update or {}).get("last")}
    except Exception as e:  # noqa: BLE001 - report to the UI, do not hang the stream
        yield "error", {"message": str(e)[:300]}
    finally:
        RUNNING.discard(case_id)
    yield "run_finished", {"stage": final.get("stage"), "status": final.get("status"), "steps": final.get("steps", [])}


async def run_events(case_id: str) -> AsyncIterator[str]:
    """One run as Server-Sent Events text."""
    async for name, data in events(case_id):
        yield sse(name, data)


async def _background(case_id: str) -> None:
    try:
        async for name, data in events(case_id, claimed=True):
            live.publish(case_id, name, data)
    except Exception:  # pragma: no cover - events() reports its own errors
        log.exception("background run failed for %s", case_id)
        RUNNING.discard(case_id)


def start_run(case_id: str) -> bool:
    """Start a run in the background and publish it on the case's live channel. False if one is running."""
    if case_id in RUNNING:
        return False
    RUNNING.add(case_id)
    task = asyncio.get_running_loop().create_task(_background(case_id))
    _TASKS.add(task)
    task.add_done_callback(_TASKS.discard)
    return True
