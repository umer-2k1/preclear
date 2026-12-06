from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.db.models import AgentRun, AuditEvent, Case, ToolCall
from app.schemas import CaseOut
from app.workflow.thread import build_thread

router = APIRouter(prefix="/api", tags=["workflow"])


def _row(obj, cols: tuple[str, ...]) -> dict:
    return {c: getattr(obj, c) for c in cols}


@router.get("/cases/{case_id}/thread")
def case_thread(case_id: str, s: Session = Depends(get_session)) -> list[dict]:
    case = s.get(Case, case_id)
    if not case:
        raise HTTPException(404, f"case {case_id} not found")
    events = [_row(e, ("id", "actor", "action", "detail", "created_at"))
              for e in s.scalars(select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.id))]
    runs = {r.id: _row(r, ("id", "model", "tokens_in", "tokens_out", "latency_ms"))
            for r in s.scalars(select(AgentRun).where(AgentRun.case_id == case_id))}
    calls: dict[int, list[dict]] = {}
    if runs:
        for c in s.scalars(select(ToolCall).where(ToolCall.agent_run_id.in_(runs)).order_by(ToolCall.id)):
            calls.setdefault(c.agent_run_id, []).append(_row(c, ("id", "tool", "input", "output", "status", "latency_ms")))
    return build_thread(CaseOut.model_validate(case).model_dump(), events, runs, calls)
