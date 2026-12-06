from app.policy.match import guard, outcome
from app.policy.policies import POLICIES

POLICY = POLICIES[("Lakeshore HMO", "74160")]  # pain_features, prior_workup


def test_guard_keeps_valid_results_in_policy_order():
    r = guard(POLICY, [
        {"id": "prior_workup", "result": "met", "evidence_ids": [5], "rationale": "Ultrasound nondiagnostic."},
        {"id": "pain_features", "result": "met", "evidence_ids": [4, "6"], "rationale": "3 weeks with fever."},
    ], {4, 5, 6})
    assert [(x.criterion_id, x.result, x.evidence_ids) for x in r] == [
        ("pain_features", "met", [4, 6]), ("prior_workup", "met", [5])]
    assert outcome(r) == "all_met"


def test_met_without_valid_evidence_becomes_unknown():
    r = guard(POLICY, [{"id": "pain_features", "result": "met", "evidence_ids": [99], "rationale": "x"}], {1})
    assert r[0].result == "unknown" and r[0].rationale.startswith("No source cited")


def test_skipped_and_invalid_results_are_unknown():
    r = guard(POLICY, [{"id": "pain_features", "result": "probably"}, {"id": "made_up", "result": "met"}], set())
    assert [x.result for x in r] == ["unknown", "unknown"]
    assert r[1].rationale == "Not assessed by the model."
    assert outcome(r) == "gaps"


def test_not_met_is_a_gap():
    r = guard(POLICY, [{"id": "pain_features", "result": "not_met", "evidence_ids": []},
                       {"id": "prior_workup", "result": "met", "evidence_ids": [1]}], {1})
    assert outcome(r) == "gaps"
