from app.intake.mapping import CaseDraft, Skip, map_order, patient_name, payer_name

MRI = {
    "resourceType": "ServiceRequest",
    "id": "sr1",
    "status": "active",
    "code": {"coding": [{"system": "http://www.ama-assn.org/go/cpt", "code": "72148"}], "text": "MRI lumbar spine w/o contrast"},
    "reasonCode": [{"coding": [{"system": "http://hl7.org/fhir/sid/icd-10-cm", "code": "M54.16"}]}],
    "subject": {"reference": "Patient/p1"},
}
PATIENT = {"resourceType": "Patient", "name": [{"given": ["Camila"], "family": "Lopez"}]}
COVERAGE = {"status": "active", "payor": [{"display": "Northwind Health"}], "class": [{"name": "PPO Gold"}]}


def test_mri_order_maps_to_case_with_cpt_icd_and_payer():
    d = map_order("hapi", MRI, PATIENT, [COVERAGE])
    assert isinstance(d, CaseDraft)
    assert d.source_order_ref == "hapi:ServiceRequest/sr1"
    assert d.service_code == "72148"
    assert d.diagnosis_codes == ["M54.16"]
    assert d.payer == "Northwind Health PPO Gold"
    assert d.patient_name == "Camila Lopez"


def test_closed_order_is_skipped():
    assert isinstance(map_order("epic", {**MRI, "status": "completed"}, None, []), Skip)


def test_lab_order_is_skipped():
    lab = {**MRI, "category": [{"coding": [{"system": "http://snomed.info/sct", "code": "108252007"}]}]}
    r = map_order("epic", lab, None, [])
    assert isinstance(r, Skip) and "lab" in r.reason


def test_missing_coverage_means_unknown_payer_not_a_guess():
    d = map_order("epic", MRI, None, [])
    assert isinstance(d, CaseDraft) and d.payer is None


def test_order_without_cpt_uses_text():
    no_cpt = {**MRI, "code": {"text": "Cast application"}}
    d = map_order("epic", no_cpt, None, [])
    assert isinstance(d, CaseDraft) and d.service_code == "Cast application"


def test_patient_name_prefers_text_and_payer_skips_inactive():
    assert patient_name({"name": [{"text": "Elijah Davis"}]}) == "Elijah Davis"
    assert payer_name([{"status": "cancelled", "payor": [{"display": "Old"}]}, COVERAGE]) == "Northwind Health PPO Gold"
