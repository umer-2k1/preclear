from app.evidence.facts import condition_facts, order_facts

COND = {
    "id": "c1",
    "clinicalStatus": {"coding": [{"code": "active"}]},
    "code": {"coding": [{"code": "M54.16", "display": "Radiculopathy, lumbar region"}], "text": "Radiculopathy, lumbar region"},
}


def test_active_condition_becomes_diagnosis_fact():
    [f] = condition_facts("hapi", [COND])
    assert (f.label, f.value, f.source_type, f.source_ref) == (
        "Diagnosis", "M54.16 Radiculopathy, lumbar region", "fhir", "hapi:Condition/c1")


def test_resolved_condition_is_skipped():
    resolved = {**COND, "clinicalStatus": {"coding": [{"code": "resolved"}]}}
    assert condition_facts("hapi", [resolved]) == []


def test_order_facts_skip_order_notes():
    order = {"id": "o1", "code": {"coding": [{"code": "72148"}], "text": "MRI lumbar spine"},
             "requester": {"display": "Dr. Priya Raman"}, "note": [{"text": "Demo scenario: gap"}]}
    facts = order_facts("hapi", order)
    assert [(f.label, f.value) for f in facts] == [
        ("Ordered service", "72148 MRI lumbar spine"), ("Ordering provider", "Dr. Priya Raman")]
    assert all("Demo" not in f.value for f in facts)
