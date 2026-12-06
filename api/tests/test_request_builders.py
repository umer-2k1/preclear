from app.request.context import RequestContext, Support
from app.request.pas import build_bundle
from app.request.x12 import build_278

CTX = RequestContext(
    case_id="AUTH-1004", patient_id="p1", patient_name="Derrick Moss", birth_date="1964-03-02", gender="male",
    member_id="LKS-220871", payer="Lakeshore HMO Select", requester="Dr. Alan Brooks", cpt="74160",
    service="CT abdomen with contrast", icd10=["R10.31"], created="2026-12-06",
    supports=[Support("Pain 2+ weeks.", "Symptom duration", "RLQ pain 3 weeks", "right lower quadrant pain for 3 weeks",
                      "hapi:DocumentReference/d1")],
)


def _claim(bundle):
    return next(e["resource"] for e in bundle["entry"] if e["resource"]["resourceType"] == "Claim")


def test_bundle_has_preauthorization_claim_with_codes():
    b = build_bundle(CTX)
    assert b["type"] == "collection"
    c = _claim(b)
    assert c["use"] == "preauthorization"
    assert c["item"][0]["productOrService"]["coding"][0]["code"] == "74160"
    assert c["diagnosis"][0]["diagnosisCodeableConcept"]["coding"][0]["code"] == "R10.31"
    assert c["insurer"]["reference"] == "Organization/org-lakeshore-hmo-select"


def test_supporting_info_cites_quote_and_source():
    s = _claim(build_bundle(CTX))["supportingInfo"][0]
    assert "right lower quadrant pain for 3 weeks" in s["valueString"]
    assert s["valueReference"]["reference"] == "DocumentReference/d1"


def test_278_view_fields():
    x = build_278(CTX)
    assert x["UM"]["request_category"].startswith("HS")
    assert x["service"]["code"] == "74160"
    assert x["diagnoses"] == [{"qualifier": "ABK", "code": "R10.31"}]
    assert x["subscriber"]["member_id"] == "LKS-220871"
