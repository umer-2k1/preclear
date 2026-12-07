from app.browser.form import SUMMARY_CHARS, portal_form

BUNDLE = {"resourceType": "Bundle", "entry": [
    {"resource": {"resourceType": "Claim", "use": "preauthorization",
                  "diagnosis": [{"diagnosisCodeableConcept": {"coding": [{"code": "M54.16"}]}}],
                  "item": [{"productOrService": {"coding": [{"code": "72148"}]}}]}},
    {"resource": {"resourceType": "Patient", "name": [{"text": "Maria Alvarez"}], "birthDate": "1987-09-12"}},
]}


def test_form_values_in_order():
    form = dict(portal_form({"pas_bundle": BUNDLE, "letter": "Short letter."}, {"member_id": "HUMANA123"}))
    assert form == {"Member ID": "HUMANA123", "Patient date of birth": "1987-09-12", "Patient name": "Maria Alvarez",
                    "Procedure code (CPT)": "72148", "Diagnosis code (ICD-10)": "M54.16",
                    "Ordering provider NPI": "1999999984", "Clinical summary": "Short letter."}


def test_member_id_comes_from_the_chart_request():
    req = {"pas_bundle": BUNDLE, "letter": "x", "x12_278": {"subscriber": {"member_id": "NWH-448120"}}}
    assert dict(portal_form(req, {"member_id": "HUMANA123"}))["Member ID"] == "NWH-448120"


def test_long_letter_is_cut_on_a_word():
    summary = dict(portal_form({"pas_bundle": BUNDLE, "letter": "word " * 1000}, None))["Clinical summary"]
    assert len(summary) <= SUMMARY_CHARS + 2 and summary.endswith(" …")
