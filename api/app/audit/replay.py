"""Audit replay: one time-ordered list of audit events and agent runs for a case."""

from datetime import datetime
from typing import Any


def timeline(events: list[dict[str, Any]], runs: list[dict[str, Any]],
             calls: dict[int, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Merge audit events and agent runs by time. Each step has `t`, `kind` and `step`."""
    steps = [{"kind": "event", "at": e["created_at"], **e} for e in events]
    steps += [{"kind": "agent_run", "at": r["started_at"], **r, "tool_calls": calls.get(r["id"], [])} for r in runs]
    # Runs sort before the events they wrote at the same instant.
    steps.sort(key=lambda s: (s["at"], s["kind"] != "agent_run", s["id"]))
    start: datetime | None = steps[0]["at"] if steps else None
    for i, s in enumerate(steps):
        s["step"] = i + 1
        s["t"] = round((s["at"] - start).total_seconds(), 3) if start else 0
    return steps


def totals(runs: list[dict[str, Any]]) -> dict[str, Any]:
    """Token, cost and time totals, overall and per graph node."""
    by_node: dict[str, dict[str, Any]] = {}
    for r in runs:
        n = by_node.setdefault(r["node"], {"node": r["node"], "runs": 0, "tokens_in": 0, "tokens_out": 0,
                                            "cost": 0.0, "latency_ms": 0})
        n["runs"] += 1
        n["tokens_in"] += r["tokens_in"] or 0
        n["tokens_out"] += r["tokens_out"] or 0
        n["cost"] = round(n["cost"] + float(r["cost"] or 0), 6)
        n["latency_ms"] += r["latency_ms"] or 0
    nodes = list(by_node.values())
    return {"runs": len(runs), "tokens_in": sum(n["tokens_in"] for n in nodes),
            "tokens_out": sum(n["tokens_out"] for n in nodes),
            "cost": round(sum(n["cost"] for n in nodes), 6),
            "latency_ms": sum(n["latency_ms"] for n in nodes), "by_node": nodes}
