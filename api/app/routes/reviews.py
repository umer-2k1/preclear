from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.db.models import Case, Review
from app.request.approval import GateError, decide
from app.schemas import CaseOut

router = APIRouter(prefix="/api", tags=["reviews"])


class ReviewIn(BaseModel):
    decision: Literal["approved", "rejected"]
    reviewer: str = Field(min_length=1, max_length=120)
    comment: str | None = Field(default=None, max_length=2000)


@router.get("/reviews")
def list_reviews(decision: str = "pending", s: Session = Depends(get_session)) -> list[dict]:
    rows = s.execute(select(Review, Case).join(Case, Case.id == Review.case_id)
                     .where(Review.decision == decision).order_by(Review.id.desc())).all()
    return [{"id": r.id, "gate": r.gate, "decision": r.decision, "comment": r.comment, "reviewer": r.reviewer,
             "created_at": r.created_at, "case": CaseOut.model_validate(c).model_dump()} for r, c in rows]


@router.post("/cases/{case_id}/review", response_model=CaseOut)
def review_case(case_id: str, body: ReviewIn, s: Session = Depends(get_session)) -> Case:
    try:
        return decide(s, case_id, body.decision, body.reviewer, body.comment)
    except GateError as e:
        raise HTTPException(409, str(e)) from e
