import re

import pytest

from app.workflow.plain import card

CASE = {"id": "AUTH-1001", "patient_name": "Maria Alvarez", "payer": "Northwind Health PPO Gold",
        "service_display": "MRI lumbar spine without contrast", "service_code": "72148"}
JARGON = re.compile(r"\b(A1|A3|A4|CPT|ICD|PAS|X12|278|270|271|FHIR|HAPI|JSON)\b")

EVENTS = [
    ("intake.case_created", {"order": "hapi:ServiceRequest/1"}),
    ("coverage.decided", {"decision": "required", "reason": "x"}),
    ("evidence.collected", {"fhir_facts": 3, "note_facts": 10, "notes": 2, "dropped": 0}),
    ("policy.matched", {"policy_id": "NWH-IMG-014", "met": 3, "not_met": 1, "unknown": 0}),
    ("request.prepared", {"supports": 7}),
    ("review.decided", {"decision": "approved", "reviewer": "Sara Khan"}),
    ("browser.session", {"status": "done", "steps": 14, "browser_session_id": 1}),
    ("payer.responded", {"review_action": "A1", "channel": "portal", "preAuthRef": "NWH-1", "kind": "request"}),
    ("payer.responded", {"review_action": "A4", "reason": "Send the X-ray report", "kind": "request"}),
    ("followup.drafted", {"kind": "appeal", "addressed": True, "reason": "too short", "evidence_ids": [1, 2]}),
    ("appointment.booked", {"status": "booked", "start": "2026-12-10T09:00:00-06:00", "auth": "NWH-1"}),
    ("document.added", {"title": "Outside PT note", "chars": 265}),
]


@pytest.mark.parametrize(("action", "detail"), EVENTS)
def test_every_step_has_a_plain_card(action, detail):
    c = card(action, detail, CASE, {"active": True})
    assert c["title"] and c["agent"] and c["tone"] in {"ok", "warn", "bad", "info"}
    assert not JARGON.search(c["title"] + " " + c["summary"]), c


def test_tone_follows_the_outcome():
    assert card("payer.responded", {"review_action": "A1"}, CASE)["tone"] == "ok"
    assert card("payer.responded", {"review_action": "A3", "reason": "x"}, CASE)["tone"] == "bad"
    assert card("payer.responded", {"review_action": "A4"}, CASE)["tone"] == "warn"
    assert card("policy.matched", {"policy_id": "P", "met": 4}, CASE)["summary"] == "All 4 rules are met."


def test_insurance_card_reads_like_a_sentence():
    c = card("coverage.decided", {"decision": "required"}, CASE, {"active": True})
    assert c["title"] == "Checked Maria's insurance"
    assert c["summary"].startswith("Northwind Health PPO Gold is active.")
