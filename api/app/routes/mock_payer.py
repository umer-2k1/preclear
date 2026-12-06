from typing import Any

from fastapi import APIRouter, Body, HTTPException

from app.mock_payer.pas import InvalidRequest, followup_response, respond

router = APIRouter(prefix="/mock/pas", tags=["mock payer"])


@router.post("/{payer}/Claim/$submit")
def pas_submit(payer: str, bundle: dict[str, Any] = Body(...)) -> dict[str, Any]:
    """Mock Da Vinci PAS endpoint (D-022). `payer` is a path label only; the insurer in the bundle decides."""
    try:
        return respond(bundle)
    except InvalidRequest as e:
        raise HTTPException(400, {"resourceType": "OperationOutcome",
                                  "issue": [{"severity": "error", "code": "invalid", "diagnostics": str(e)}]}) from e


@router.post("/{payer}/Claim/$followup")
def pas_followup(payer: str, body: dict[str, Any] = Body(...)) -> dict[str, Any]:
    """Mock reply to a payer information request, or an appeal of a denial (SPEC-010)."""
    try:
        return followup_response(body)
    except InvalidRequest as e:
        raise HTTPException(400, str(e)) from e
