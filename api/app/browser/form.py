"""Portal form values from the prepared request (SPEC-009). Pure: no browser, no database."""

from typing import Any

from app.coverage.eligibility import PROVIDER

SUMMARY_CHARS = 1500


def _resource(bundle: dict[str, Any], kind: str) -> dict[str, Any]:
    return next((e["resource"] for e in bundle.get("entry", []) if e["resource"].get("resourceType") == kind), {})


def portal_form(request: dict[str, Any], coverage: dict[str, Any] | None) -> list[tuple[str, str]]:
    """Ordered (field label, value) pairs, in the order a person fills the form.

    Labels match the portal's <label> text, so the agent finds fields the way a person does.
    """
    bundle = request["pas_bundle"]
    claim, patient = _resource(bundle, "Claim"), _resource(bundle, "Patient")
    cpt = claim["item"][0]["productOrService"]["coding"][0]["code"]
    icd = claim["diagnosis"][0]["diagnosisCodeableConcept"]["coding"][0]["code"]
    name = (patient.get("name") or [{}])[0].get("text", "")
    letter = (request.get("letter") or "").strip()
    summary = letter if len(letter) <= SUMMARY_CHARS else letter[:SUMMARY_CHARS].rsplit(" ", 1)[0] + " …"
    return [
        # The chart member ID, as in the request. The eligibility check ID is a clearinghouse test ID in the demo.
        ("Member ID", ((request.get("x12_278") or {}).get("subscriber") or {}).get("member_id")
         or (coverage or {}).get("member_id") or ""),
        ("Patient date of birth", patient.get("birthDate", "")),
        ("Patient name", name),
        ("Procedure code (CPT)", cpt),
        ("Diagnosis code (ICD-10)", icd),
        ("Ordering provider NPI", PROVIDER["npi"]),
        ("Clinical summary", summary),
    ]
