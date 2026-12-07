"""Seed demo patients on the HAPI FHIR server. Safe to re-run (conditional create).

Usage (from api/):  .venv/bin/python -m scripts.seed_hapi [--charts-only]

--charts-only seeds patients, insurance, conditions and notes with no orders, and revokes open demo
orders, so the doctor signs the orders on the Order entry page (SPEC-013).
"""

import asyncio
import base64
import sys
from typing import Any

import httpx

from app.config import get_settings
from app.fhir.sources import DEMO_TAG_CODE, DEMO_TAG_SYSTEM
from app.fhir.demo_patients import DEMO
from app.fhir.ehr import ICD10, ID_SYS, Ehr, order_resource

TAG = {"tag": [{"system": DEMO_TAG_SYSTEM, "code": DEMO_TAG_CODE}]}


def _entry(rid: str, resource: dict[str, Any], ident: str) -> dict[str, Any]:
    """Transaction entry that creates the resource only if our identifier is not there yet."""
    resource = {**resource, "meta": TAG, "identifier": [{"system": ID_SYS, "value": ident}]}
    return {
        "fullUrl": f"urn:uuid:{rid}",
        "resource": resource,
        "request": {"method": "POST", "url": resource["resourceType"], "ifNoneExist": f"identifier={ID_SYS}|{ident}"},
    }


def bundle_for(p: dict[str, Any], charts_only: bool = False) -> dict[str, Any]:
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
        *([] if charts_only else [_entry(f"sr-{mrn}", order_resource(
            p, p["cpt"], f"Demo scenario: {p['story']}", f"urn:uuid:{pat}"), f"{mrn}-order")]),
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


async def _orders(charts_only: bool) -> int:
    """charts-only: revoke open demo orders. Default: reopen the seeded scenario orders."""
    ehr = Ehr()
    try:
        if charts_only:
            return await ehr.revoke_open_orders()
        return await ehr.set_order_status([f"{p['mrn']}-order" for p in DEMO], "active")
    finally:
        await ehr.aclose()


def main() -> int:
    charts_only = "--charts-only" in sys.argv
    base = get_settings().hapi_fhir_base
    with httpx.Client(timeout=60, headers={"Content-Type": "application/fhir+json"}) as http:
        for p in DEMO:
            r = http.post(base, json=bundle_for(p, charts_only))
            if r.status_code >= 300:
                print(f"FAIL {p['mrn']}: {r.status_code} {r.text[:300]}")
                return 1
            statuses = [e["response"]["status"].split()[0] for e in r.json().get("entry", [])]
            print(f"{p['mrn']} {p['given']} {p['family']:8} {p['cpt']}  created={statuses.count('201')} existing={statuses.count('200')}")
    changed = asyncio.run(_orders(charts_only))
    if charts_only:
        print(f"revoked {changed} open demo orders; sign new orders on the Order entry page")
    elif changed:
        print(f"reopened {changed} scenario orders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
