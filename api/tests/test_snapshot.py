from datetime import UTC, datetime
from decimal import Decimal

import pytest

from scripts.snapshot import _decode, _encode, rewind_to_gate

T = "2026-12-06T10:00:00+00:00"
LATER = "2026-12-06T11:00:00+00:00"


def _data():
    return {
        "cases": [{"id": "AUTH-1", "stage": "closed", "status": "approved", "next_action": None, "updated_at": LATER},
                  {"id": "AUTH-2", "stage": "closed", "status": "approved", "next_action": None, "updated_at": LATER}],
        "reviews": [{"id": 1, "case_id": "AUTH-1", "gate": "submit", "decision": "approved", "reviewer": "Sara",
                     "comment": "ok", "decided_at": LATER, "created_at": T}],
        "submissions": [{"id": 5, "case_id": "AUTH-1", "created_at": LATER},
                        {"id": 6, "case_id": "AUTH-2", "created_at": LATER}],
        "payer_responses": [{"id": 1, "submission_id": 5}, {"id": 2, "submission_id": 6}],
        "agent_runs": [{"id": 1, "case_id": "AUTH-1", "started_at": "2026-12-06T09:00:00+00:00"},
                       {"id": 2, "case_id": "AUTH-1", "started_at": LATER}],
        "tool_calls": [{"id": 1, "agent_run_id": 1}, {"id": 2, "agent_run_id": 2}],
        "browser_sessions": [{"id": 1, "case_id": "AUTH-1", "created_at": LATER}],
        "audit_events": [{"id": 1, "case_id": "AUTH-1", "created_at": T}, {"id": 2, "case_id": "AUTH-1", "created_at": LATER}],
        "case_documents": [], "tasks": [],
    }


def test_rewind_drops_only_that_case_after_gate():
    out = rewind_to_gate(_data(), "AUTH-1")
    case = {c["id"]: c for c in out["cases"]}
    assert case["AUTH-1"]["status"] == "needs_review" and case["AUTH-2"]["status"] == "approved"
    assert out["reviews"][0]["decision"] == "pending" and out["reviews"][0]["reviewer"] is None
    assert [r["id"] for r in out["submissions"]] == [6]
    assert [r["id"] for r in out["payer_responses"]] == [2]
    assert [r["id"] for r in out["agent_runs"]] == [1] and [r["id"] for r in out["tool_calls"]] == [1]
    assert out["browser_sessions"] == [] and [e["id"] for e in out["audit_events"]] == [1]


def test_rewind_needs_a_gate():
    with pytest.raises(ValueError):
        rewind_to_gate(_data(), "AUTH-2")


def test_encode_decode_types():
    assert _encode(datetime(2026, 1, 1, tzinfo=UTC)) == "2026-01-01T00:00:00+00:00"
    assert _encode(Decimal("0.01")) == "0.01"
    row = _decode("agent_runs", {"cost": "0.01", "started_at": "2026-01-01T00:00:00+00:00", "node": "x"})
    assert row["cost"] == Decimal("0.01") and row["started_at"].year == 2026
