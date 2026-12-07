"""Demo EHR order entry (SPEC-013). The doctor signs an order; intake picks it up like any other order."""

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.fhir.demo_patients import DEMO
from app.fhir.ehr import CATALOG, Ehr
from app.fhir.sources import HapiSource
from app.intake.service import scan

router = APIRouter(prefix="/api/ehr", tags=["ehr"])


class OrderIn(BaseModel):
    mrn: str
    cpt: str
    reason: str = Field(default="", max_length=1000)


class _OnePatient(HapiSource):
    """Intake over one patient only, so signing an order does not rescan the whole EHR."""

    def __init__(self, pid: str) -> None:
        super().__init__()
        self.pid = pid

    async def patient_ids(self) -> list[str]:
        return [self.pid]


@router.get("/patients")
def patients() -> dict:
    return {
        "patients": [{
            "mrn": p["mrn"], "name": f"{p['given']} {p['family']}", "gender": p["gender"], "birth": p["birth"],
            "payer": p["payer"], "plan": p["plan"], "member": p["member"],
            "icd": p["icd"], "dx": p["dx"], "requester": p["requester"], "cpt": p["cpt"],
        } for p in DEMO],
        "procedures": [{"cpt": c, "display": d} for c, d in CATALOG.items()],
    }


@router.post("/orders")
async def sign_order(body: OrderIn) -> dict:
    if body.cpt not in CATALOG:
        raise HTTPException(422, "unknown procedure")
    if body.mrn not in {p["mrn"] for p in DEMO}:
        raise HTTPException(404, "unknown patient")
    ehr = Ehr()
    try:
        pid = await ehr.patient_id(body.mrn)
        order_id = await ehr.sign_order(body.mrn, body.cpt, body.reason.strip())
    except LookupError as e:
        raise HTTPException(409, str(e)) from e
    except httpx.HTTPError as e:
        raise HTTPException(502, f"EHR write failed: {e}") from e
    finally:
        await ehr.aclose()

    source = _OnePatient(pid)
    try:
        results = await scan(source)
    finally:
        await source.aclose()
    ref = f"hapi:ServiceRequest/{order_id}"
    hit = next((r for r in results if r.order_ref == ref), None)
    return {"order_ref": ref, "case_id": hit.case_id if hit else None,
            "intake": hit.outcome if hit else "not_found", "reason": hit.reason if hit else None}
