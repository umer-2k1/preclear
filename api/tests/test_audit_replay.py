from datetime import UTC, datetime, timedelta

from app.audit.replay import timeline, totals

T0 = datetime(2026, 12, 6, 10, tzinfo=UTC)


def test_timeline_merges_and_orders():
    events = [{"id": 1, "action": "case.created", "created_at": T0},
              {"id": 2, "action": "evidence.collected", "created_at": T0 + timedelta(seconds=5)}]
    runs = [{"id": 9, "node": "evidence", "started_at": T0 + timedelta(seconds=5)}]
    steps = timeline(events, runs, {9: [{"tool": "fhir.read"}]})
    assert [s["kind"] for s in steps] == ["event", "agent_run", "event"]
    assert [s["step"] for s in steps] == [1, 2, 3]
    assert steps[1]["t"] == 5 and steps[1]["tool_calls"] == [{"tool": "fhir.read"}]


def test_timeline_empty():
    assert timeline([], [], {}) == []


def test_totals_by_node():
    runs = [{"node": "evidence", "tokens_in": 10, "tokens_out": 20, "cost": 0.001, "latency_ms": 100},
            {"node": "evidence", "tokens_in": 5, "tokens_out": 5, "cost": 0.002, "latency_ms": None},
            {"node": "submit", "tokens_in": 0, "tokens_out": 0, "cost": 0, "latency_ms": 50}]
    t = totals(runs)
    assert t["runs"] == 3 and t["tokens_in"] == 15 and t["cost"] == 0.003 and t["latency_ms"] == 150
    assert [n["node"] for n in t["by_node"]] == ["evidence", "submit"]
