"""The human approval gate before submission (SPEC-008, D-021)."""

from datetime import UTC, datetime
from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AuditEvent, Case, Review

Decision = Literal["approved", "rejected"]
SEND_GATES = ("submit", "info_reply", "appeal")  # every one of these sends something to the payer


class GateError(RuntimeError):
    pass


def decide(s: Session, case_id: str, decision: Decision, reviewer: str, comment: str | None) -> Case:
    """Record the person's decision on the open submit gate and move the case."""
    c = s.get(Case, case_id)
    if c is None:
        raise GateError(f"case {case_id} not found")
    review = s.scalar(select(Review).where(Review.case_id == case_id, Review.gate.in_(SEND_GATES),
                                           Review.decision == "pending").order_by(Review.id.desc()))
    if review is None or c.status != "needs_review":
        raise GateError(f"case {case_id} has no open approval")
    review.decision, review.reviewer, review.decided_at = decision, reviewer, datetime.now(UTC)
    if comment:
        review.comment = comment
    if decision == "approved":
        c.stage, c.status, c.next_action = "submit", "agent_working", "Submit to payer"
    elif review.gate == "submit":
        c.stage, c.status, c.next_action = "prepare", "needs_review", "Edit request"
    else:
        c.status, c.next_action = "needs_review", "Edit the reply or add records"
    s.add(AuditEvent(case_id=case_id, actor=reviewer, action="review.decided",
                     detail={"gate": review.gate, "decision": decision, "comment": comment}))
    s.commit()
    return c
