from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.db.models import Case, PayerResponse, Submission
from app.schemas import CaseOut

router = APIRouter(prefix="/api", tags=["follow-up"])


@router.get("/payer-responses")
def payer_responses(s: Session = Depends(get_session)) -> list[dict]:
    """Every payer answer, newest first, with its case (Follow-up page)."""
    rows = s.execute(select(PayerResponse, Submission, Case)
                     .join(Submission, Submission.id == PayerResponse.submission_id)
                     .join(Case, Case.id == Submission.case_id)
                     .order_by(PayerResponse.id.desc())).all()
    return [{"id": r.id, "status": r.status, "review_action_code": r.review_action_code, "reason": r.reason,
             "created_at": r.created_at, "channel": sub.channel, "auth_ref": sub.external_id,
             "case": CaseOut.model_validate(c).model_dump()} for r, sub, c in rows]
