from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit.replay import timeline, totals
from app.db import get_session
from app.db.models import AgentRun, AuditEvent, Case, ToolCall
from app.schemas import CaseOut

router = APIRouter(prefix="/api", tags=["audit"])

RUN_COLS = ("id", "node", "model_role", "model", "tokens_in", "tokens_out", "cost", "latency_ms", "started_at", "ended_at")


def _row(obj, cols: tuple[str, ...]) -> dict:
    return {c: getattr(obj, c) for c in cols}


def _runs(s: Session, case_id: str | None = None) -> list[dict]:
    q = select(AgentRun).order_by(AgentRun.id)
    if case_id:
        q = q.where(AgentRun.case_id == case_id)
    return [{**_row(r, RUN_COLS), "case_id": r.case_id, "cost": float(r.cost or 0)} for r in s.scalars(q)]


@router.get("/cases/{case_id}/replay")
def case_replay(case_id: str, s: Session = Depends(get_session)) -> dict:
    """Every audit event and agent run of a case in time order, with totals (SPEC-011)."""
    case = s.get(Case, case_id)
    if not case:
        raise HTTPException(404, f"case {case_id} not found")
    events = [_row(e, ("id", "actor", "action", "detail", "screenshot_ref", "created_at"))
              for e in s.scalars(select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.id))]
    runs = _runs(s, case_id)
    calls: dict[int, list[dict]] = {}
    if runs:
        q = select(ToolCall).where(ToolCall.agent_run_id.in_([r["id"] for r in runs])).order_by(ToolCall.id)
        for c in s.scalars(q):
            calls.setdefault(c.agent_run_id, []).append(_row(c, ("id", "tool", "input", "output", "status", "latency_ms")))
    return {"case": CaseOut.model_validate(case).model_dump(), "steps": timeline(events, runs, calls), "totals": totals(runs)}


@router.get("/costs")
def costs(s: Session = Depends(get_session)) -> dict:
    """Token and cost totals for all cases, per node and per case."""
    runs = _runs(s)
    per_case: dict[str, list[dict]] = {}
    for r in runs:
        per_case.setdefault(r["case_id"], []).append(r)
    cases = [{"case_id": cid, **{k: v for k, v in totals(rs).items() if k != "by_node"}} for cid, rs in sorted(per_case.items())]
    return {**totals(runs), "cases": cases}
