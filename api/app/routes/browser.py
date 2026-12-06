from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_session
from app.db.models import BrowserSession, Case

router = APIRouter(prefix="/api", tags=["browser"])


def _out(bs: BrowserSession, case: Case | None = None) -> dict:
    return {"id": bs.id, "case_id": bs.case_id, "portal": bs.portal, "status": bs.status, "steps": bs.steps,
            "created_at": bs.created_at, "patient_name": case.patient_name if case else None,
            "service_display": case.service_display if case else None}


@router.get("/browser-sessions")
def list_sessions(case_id: str | None = None, s: Session = Depends(get_session)) -> list[dict]:
    q = select(BrowserSession, Case).join(Case, Case.id == BrowserSession.case_id).order_by(BrowserSession.id.desc())
    if case_id:
        q = q.where(BrowserSession.case_id == case_id)
    return [_out(bs, c) for bs, c in s.execute(q)]


@router.get("/screenshots/{session_id}/{name}")
def screenshot(session_id: int, name: str) -> FileResponse:
    """Browser agent screenshots (SPEC-009). Names are NN.png only."""
    if not (len(name) == 6 and name[:2].isdigit() and name.endswith(".png")):
        raise HTTPException(404)
    path = get_settings().screenshots_dir / str(session_id) / name
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path, media_type="image/png")
