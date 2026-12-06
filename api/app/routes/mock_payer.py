from typing import Any

from fastapi import APIRouter, Body, HTTPException

from app.mock_payer.pas import InvalidRequest, respond

router = APIRouter(prefix="/mock/pas", tags=["mock payer"])


@router.post("/{payer}/Claim/$submit")
def pas_submit(payer: str, bundle: dict[str, Any] = Body(...)) -> dict[str, Any]:
    """Mock Da Vinci PAS endpoint (D-022). `payer` is a path label only; the insurer in the bundle decides."""
    try:
        return respond(bundle)
    except InvalidRequest as e:
        raise HTTPException(400, {"resourceType": "OperationOutcome",
                                  "issue": [{"severity": "error", "code": "invalid", "diagnostics": str(e)}]}) from e
