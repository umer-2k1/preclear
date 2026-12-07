"""Run the case graph and turn its stream into Server-Sent Events (SPEC-006)."""

import json
from collections.abc import AsyncIterator
from typing import Any

from app.workflow.graph import GRAPH


def sse(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


# Cases with a run in progress. One run per case: two runs at once would save the same agent output twice.
RUNNING: set[str] = set()


async def run_events(case_id: str) -> AsyncIterator[str]:
    if case_id in RUNNING:
        yield sse("error", {"message": "Agents are already working on this case."})
        yield sse("run_finished", {"stage": None, "status": None, "steps": []})
        return
    RUNNING.add(case_id)
    yield sse("run_started", {"case_id": case_id})
    final: dict[str, Any] = {}
    try:
        async for mode, chunk in GRAPH.astream({"case_id": case_id, "steps": []}, stream_mode=["custom", "updates"]):
            if mode == "custom" and chunk.get("type") == "node_started":
                yield sse("node_started", {"node": chunk["node"]})
            elif mode == "updates":
                for node, update in chunk.items():
                    final.update(update or {})
                    if node != "load":
                        yield sse("node_finished", {"node": node, "summary": (update or {}).get("last")})
    except Exception as e:  # noqa: BLE001 - report to the UI, do not hang the stream
        yield sse("error", {"message": str(e)[:300]})
    finally:
        RUNNING.discard(case_id)
    yield sse("run_finished", {"stage": final.get("stage"), "status": final.get("status"), "steps": final.get("steps", [])})
