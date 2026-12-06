from app.workflow.thread import build_thread

CASE = {"id": "AUTH-1", "payer": "Northwind Health PPO Gold", "service_code": "72148",
        "service_display": "MRI lumbar spine", "patient_name": "Maria Alvarez"}
T = "2026-12-06T10:00:00Z"


def ev(id_, actor, action, detail):
    return {"id": id_, "actor": actor, "action": action, "detail": detail, "created_at": T}


def kinds(msg):
    return [p["type"] for p in msg["parts"]]


def test_full_thread_has_one_message_per_agent_step():
    events = [
        ev(1, "intake_agent", "intake.case_created", {"source": "hapi", "order": "hapi:ServiceRequest/9", "service": "72148"}),
        ev(2, "coverage_agent", "coverage.eligibility_checked",
           {"trading_partner": "61101", "control_number": "000000001", "error": None,
            "eligibility": {"active": True, "plan": "Gold", "payer_name": "HUMANA", "member_id": "M", "pa_hints": []}}),
        ev(3, "coverage_agent", "coverage.decided",
           {"decision": "required", "reason": "Northwind Health requires prior auth for CPT 72148", "rule_source": "table"}),
        ev(4, "evidence_agent", "evidence.collected",
           {"fhir_facts": 3, "note_facts": 2, "notes": 1, "dropped": 0, "errors": [], "agent_run_id": 7}),
    ]
    runs = {7: {"model": "m", "tokens_in": 10, "tokens_out": 20, "latency_ms": 5}}
    calls = {7: [
        {"id": 1, "tool": "fhir.read:Condition", "input": {"path": "Condition"}, "output": {"entries": 1}, "status": "ok"},
        {"id": 2, "tool": "llm.extract", "input": {"note": "n", "title": "Consult"},
         "output": {"kept": 2, "dropped": 0, "reasoning": "We need facts"}, "status": "ok"},
    ]}
    msgs = build_thread(CASE, events, runs, calls)

    assert [m["agent"] for m in msgs] == ["Intake agent", "Coverage agent", "Evidence agent"]
    assert kinds(msgs[1]) == ["reasoning", "tool-call", "reasoning", "tool-call", "text"]
    stedi = msgs[1]["parts"][1]
    assert stedi["toolName"] == "stedi.eligibility" and stedi["result"]["plan"] == "Gold"
    assert "Prior auth is required" in msgs[1]["parts"][-1]["text"]

    evidence = msgs[2]
    assert "Model reasoning (Consult): We need facts" in [p.get("text") for p in evidence["parts"]][2]
    llm = [p for p in evidence["parts"] if p.get("toolName") == "llm.extract"][0]
    assert "reasoning" not in llm["result"]
    assert evidence["meta"]["model"] == "m"


def test_unknown_payer_has_no_stedi_call():
    events = [ev(1, "coverage_agent", "coverage.decided",
                 {"decision": "unknown", "reason": "Payer unknown: no Coverage on the order", "rule_source": None})]
    [m] = build_thread({**CASE, "payer": None}, events, {}, {})
    assert kinds(m) == ["reasoning", "text"]
    assert "never treated as no" in m["parts"][-1]["text"]


def test_policy_step_shows_counts_and_gaps():
    events = [ev(9, "policy_agent", "policy.matched",
                 {"policy_id": "NWH-IMG-014", "met": 3, "not_met": 1, "unknown": 0, "agent_run_id": 3})]
    calls = {3: [{"id": 5, "tool": "llm.match", "input": {"policy_id": "NWH-IMG-014"},
                  "output": {"met": 3, "reasoning": "Check each"}, "status": "ok"}]}
    [m] = build_thread(CASE, events, {3: {"model": "pro"}}, calls)
    assert m["agent"] == "Policy agent"
    assert kinds(m) == ["reasoning", "reasoning", "tool-call", "text"]
    assert "1 gap(s)" in m["parts"][-1]["text"]


def test_approval_is_a_user_message_and_submit_shows_payer_answer():
    events = [
        ev(1, "Sara Khan", "review.decided", {"gate": "submit", "decision": "approved", "comment": None}),
        ev(2, "submit_agent", "submission.sent", {"channel": "pas"}),
        ev(3, "payer", "payer.responded", {"review_action": "A4", "display": "Pended", "reason": "Need X-ray",
                                           "preAuthRef": "PA-1", "agent_run_id": 4}),
    ]
    calls = {4: [{"id": 1, "tool": "pas.submit", "input": {"url": "u"}, "output": {"review_action": "A4"}, "status": "ok"}]}
    approve, sub = build_thread(CASE, events, {}, calls)
    assert approve["role"] == "user" and approve["agent"] == "Sara Khan"
    assert sub["agent"] == "Submit agent" and sub["id"] == "evt-2"
    assert "A4 Pended: Need X-ray" in sub["parts"][-1]["text"]
