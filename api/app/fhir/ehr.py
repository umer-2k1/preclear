"""Writes to the demo EHR (seeded HAPI): orders a doctor signs and appointments the scheduler books (SPEC-013)."""

import uuid
from typing import Any

import httpx

from app.config import get_settings
from app.fhir.demo_patients import DEMO
from app.fhir.sources import DEMO_TAG_CODE, DEMO_TAG_SYSTEM

META = {"tag": [{"system": DEMO_TAG_SYSTEM, "code": DEMO_TAG_CODE}]}
ID_SYS = "urn:preclear:demo:id"
CPT = "http://www.ama-assn.org/go/cpt"
ICD10 = "http://hl7.org/fhir/sid/icd-10-cm"
OPEN = "active,on-hold,draft"

# Procedures the demo doctor can order: the services of the demo scenarios.
CATALOG = {p["cpt"]: p["service"] for p in DEMO}


def patient(mrn: str) -> dict[str, Any]:
    p = next((p for p in DEMO if p["mrn"] == mrn), None)
    if p is None:
        raise KeyError(mrn)
    return p


def order_resource(p: dict[str, Any], cpt: str, reason: str, subject: str) -> dict[str, Any]:
    """A signed order. `subject` is a Patient reference (an id or a urn in a transaction)."""
    return {
        "resourceType": "ServiceRequest", "status": "active", "intent": "order", "subject": {"reference": subject},
        "code": {"coding": [{"system": CPT, "code": cpt, "display": CATALOG[cpt]}], "text": CATALOG[cpt]},
        "reasonCode": [{"coding": [{"system": ICD10, "code": p["icd"], "display": p["dx"]}]}],
        "requester": {"display": p["requester"]},
        "note": [{"text": reason}] if reason else [],
    }


def appointment_resource(*, case_id: str, patient_id: str, order_id: str, service: str,
                         start: str, end: str, auth_ref: str | None) -> dict[str, Any]:
    return {
        "resourceType": "Appointment", "meta": META, "status": "booked",
        "identifier": [{"system": ID_SYS, "value": f"{case_id}-appt"}],
        "serviceType": [{"text": service}], "description": service,
        "start": start, "end": end,
        "basedOn": [{"reference": f"ServiceRequest/{order_id}"}],
        "participant": [{"actor": {"reference": f"Patient/{patient_id}"}, "status": "accepted"}],
        "comment": f"Prior auth {auth_ref}" if auth_ref else "Prior auth approved",
    }


def _id(r: httpx.Response) -> str:
    """Resource id from a create answer: the body, or the Location header when HAPI sends no body."""
    if r.content and r.json().get("id"):
        return r.json()["id"]
    return r.headers["Location"].split("/_history")[0].rsplit("/", 1)[-1]


class Ehr:
    def __init__(self, base: str | None = None) -> None:
        self.base = (base or get_settings().hapi_fhir_base).rstrip("/")
        self.http = httpx.AsyncClient(timeout=60, headers={"Content-Type": "application/fhir+json",
                                                           "Accept": "application/fhir+json",
                                                           "Cache-Control": "no-cache"})  # skip HAPI's search cache

    async def aclose(self) -> None:
        await self.http.aclose()

    async def patient_id(self, mrn: str) -> str:
        r = await self.http.get(f"{self.base}/Patient", params={"identifier": f"{ID_SYS}|{mrn}", "_elements": "id"})
        r.raise_for_status()
        ids = [e["resource"]["id"] for e in r.json().get("entry", [])]
        if not ids:
            raise LookupError(f"patient {mrn} is not in the EHR; run scripts.seed_hapi")
        return ids[0]

    async def sign_order(self, mrn: str, cpt: str, reason: str) -> str:
        """Write a new order (a new identifier each time). Returns the ServiceRequest id."""
        p = patient(mrn)
        pid = await self.patient_id(mrn)
        res = {**order_resource(p, cpt, reason, f"Patient/{pid}"), "meta": META,
               "identifier": [{"system": ID_SYS, "value": f"{mrn}-order-{uuid.uuid4().hex[:8]}"}]}
        r = await self.http.post(f"{self.base}/ServiceRequest", json=res)
        r.raise_for_status()
        return _id(r)

    async def revoke_open_orders(self) -> int:
        """Set every open demo order to revoked, so a new import starts empty."""
        r = await self.http.get(f"{self.base}/ServiceRequest", params={
            "_tag": f"{DEMO_TAG_SYSTEM}|{DEMO_TAG_CODE}", "status": OPEN, "_count": 200})
        r.raise_for_status()
        orders = [e["resource"] for e in r.json().get("entry", []) if e["resource"]["resourceType"] == "ServiceRequest"]
        for o in orders:
            w = await self.http.put(f"{self.base}/ServiceRequest/{o['id']}", json={**o, "status": "revoked"})
            w.raise_for_status()
        return len(orders)


    async def set_order_status(self, identifiers: list[str], status: str) -> int:
        """Set the status of the orders with these identifiers. Returns how many changed."""
        changed = 0
        for ident in identifiers:
            r = await self.http.get(f"{self.base}/ServiceRequest", params={"identifier": f"{ID_SYS}|{ident}"})
            r.raise_for_status()
            for e in r.json().get("entry", []):
                o = e["resource"]
                if o.get("status") != status:
                    w = await self.http.put(f"{self.base}/ServiceRequest/{o['id']}", json={**o, "status": status})
                    w.raise_for_status()
                    changed += 1
        return changed

    async def book(self, appointment: dict[str, Any]) -> str:
        """Create the appointment once (conditional create on its identifier). Returns its id."""
        ident = appointment["identifier"][0]
        r = await self.http.post(f"{self.base}/Appointment", json=appointment,
                                 headers={"If-None-Exist": f"identifier={ident['system']}|{ident['value']}"})
        r.raise_for_status()
        return _id(r)
