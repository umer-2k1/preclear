"""Seed demo patients on the HAPI FHIR server. Safe to re-run (conditional create).

Usage (from api/):  .venv/bin/python -m scripts.seed_hapi
"""

import base64
import sys
from typing import Any

import httpx

from app.config import get_settings
from app.fhir.sources import DEMO_TAG_CODE, DEMO_TAG_SYSTEM
from scripts.demo_patients import DEMO

TAG = {"tag": [{"system": DEMO_TAG_SYSTEM, "code": DEMO_TAG_CODE}]}
ID_SYS = "urn:preclear:demo:id"
CPT = "http://www.ama-assn.org/go/cpt"
ICD10 = "http://hl7.org/fhir/sid/icd-10-cm"


def _entry(rid: str, resource: dict[str, Any], ident: str) -> dict[str, Any]:
    """Transaction entry that creates the resource only if our identifier is not there yet."""
    resource = {**resource, "meta": TAG, "identifier": [{"system": ID_SYS, "value": ident}]}
    return {
        "fullUrl": f"urn:uuid:{rid}",
        "resource": resource,
        "request": {"method": "POST", "url": resource["resourceType"], "ifNoneExist": f"identifier={ID_SYS}|{ident}"},
    }


def bundle_for(p: dict[str, Any]) -> dict[str, Any]:
    mrn = p["mrn"]
    pat = f"pat-{mrn}"
    patient_ref = {"reference": f"urn:uuid:{pat}"}
    entries = [
        _entry(pat, {
            "resourceType": "Patient",
            "name": [{"given": [p["given"]], "family": p["family"], "text": f"{p['given']} {p['family']}"}],
            "gender": p["gender"], "birthDate": p["birth"],
        }, mrn),
        _entry(f"cov-{mrn}", {
            "resourceType": "Coverage", "status": "active", "beneficiary": patient_ref,
            "subscriberId": p["member"],
            "payor": [{"display": p["payer"]}],
            "class": [{"type": {"coding": [{"code": "plan"}]}, "value": p["plan"], "name": p["plan"]}],
        }, f"{mrn}-cov"),
        _entry(f"cond-{mrn}", {
            "resourceType": "Condition", "subject": patient_ref,
            "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active"}]},
            "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-category", "code": "problem-list-item"}]}],
            "code": {"coding": [{"system": ICD10, "code": p["icd"], "display": p["dx"]}], "text": p["dx"]},
        }, f"{mrn}-cond"),
        _entry(f"sr-{mrn}", {
            "resourceType": "ServiceRequest", "status": "active", "intent": "order", "subject": patient_ref,
            "code": {"coding": [{"system": CPT, "code": p["cpt"], "display": p["service"]}], "text": p["service"]},
            "reasonCode": [{"coding": [{"system": ICD10, "code": p["icd"], "display": p["dx"]}]}],
            "requester": {"display": p["requester"]},
            "note": [{"text": f"Demo scenario: {p['story']}"}],
        }, f"{mrn}-order"),
    ]
    for i, (date, title, text) in enumerate(p["notes"], 1):
        entries.append(_entry(f"doc-{mrn}-{i}", {
            "resourceType": "DocumentReference", "status": "current", "subject": patient_ref, "date": f"{date}T10:00:00Z",
            "type": {"text": title},
            "category": [{"coding": [{"system": "http://hl7.org/fhir/us/core/CodeSystem/us-core-documentreference-category", "code": "clinical-note"}]}],
            "content": [{"attachment": {"contentType": "text/plain", "title": title,
                                         "data": base64.b64encode(text.encode()).decode()}}],
        }, f"{mrn}-note-{i}"))
    return {"resourceType": "Bundle", "type": "transaction", "entry": entries}


def main() -> int:
    base = get_settings().hapi_fhir_base
    with httpx.Client(timeout=60, headers={"Content-Type": "application/fhir+json"}) as http:
        for p in DEMO:
            r = http.post(base, json=bundle_for(p))
            if r.status_code >= 300:
                print(f"FAIL {p['mrn']}: {r.status_code} {r.text[:300]}")
                return 1
            statuses = [e["response"]["status"].split()[0] for e in r.json().get("entry", [])]
            print(f"{p['mrn']} {p['given']} {p['family']:8} {p['cpt']}  created={statuses.count('201')} existing={statuses.count('200')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
