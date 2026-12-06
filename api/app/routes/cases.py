from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.db.models import AuditEvent, Case, Requirement, Task
from app.intake.service import list_cases
from app.schemas import AuditEventOut, CaseDetailOut, CaseOut

router = APIRouter(prefix="/api", tags=["cases"])


@router.get("/cases", response_model=list[CaseOut])
def get_cases(s: Session = Depends(get_session)) -> list[Case]:
    return list_cases(s)


@router.get("/cases/{case_id}", response_model=CaseDetailOut)
def get_case(case_id: str, s: Session = Depends(get_session)) -> CaseDetailOut:
    case = s.get(Case, case_id)
    if not case:
        raise HTTPException(404, f"case {case_id} not found")
    audit = s.scalars(select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.id)).all()
    reqs = s.scalars(select(Requirement).where(Requirement.case_id == case_id).order_by(Requirement.id)).all()
    tasks = s.scalars(select(Task).where(Task.case_id == case_id).order_by(Task.id)).all()
    return CaseDetailOut.model_validate(
        {**CaseOut.model_validate(case).model_dump(), "evidence": case.evidence, "audit": audit,
         "requirements": reqs, "tasks": tasks}
    )


@router.get("/audit/recent", response_model=list[AuditEventOut])
def recent_audit(limit: int = 20, s: Session = Depends(get_session)) -> list[AuditEvent]:
    return list(s.scalars(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(min(limit, 100))))
