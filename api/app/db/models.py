"""Tables from docs/data-model.md (SPEC-002). Text + CHECK constraints for status fields."""

from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    Numeric,
    Sequence,
    String,
    Text,
    event,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def _in(col: str, values: tuple[str, ...]) -> str:
    return f"{col} IN ({', '.join(repr(v) for v in values)})"


STAGES = ("intake", "coverage", "evidence", "policy_match", "prepare", "human_review", "submit", "follow_up", "schedule", "closed")
STATUSES = (
    "agent_working", "needs_review", "missing_records", "submitted", "payer_pended",
    "approved", "denied", "no_auth_needed", "closed",
)
RESULTS = ("met", "not_met", "unknown")
GATES = ("submit", "appeal", "info_reply", "conflict", "coverage_unknown")
DECISIONS = ("pending", "approved", "edited", "rejected")
CHANNELS = ("pas", "portal")

case_number_seq = Sequence("case_number_seq", start=1001)


class Base(DeclarativeBase):
    type_annotation_map = {dict[str, Any]: JSON}


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Case(TimestampMixin, Base):
    __tablename__ = "cases"
    __table_args__ = (
        CheckConstraint(_in("stage", STAGES), name="ck_cases_stage"),
        CheckConstraint(_in("status", STATUSES), name="ck_cases_status"),
    )

    id: Mapped[str] = mapped_column(
        String(20), primary_key=True,
        server_default=func.concat("AUTH-", case_number_seq.next_value()),
    )
    source_order_ref: Mapped[str] = mapped_column(String(200), unique=True)
    patient_ref: Mapped[str] = mapped_column(String(200))
    patient_name: Mapped[str | None] = mapped_column(String(200))
    service_code: Mapped[str] = mapped_column(String(20))
    service_display: Mapped[str | None] = mapped_column(String(200))
    diagnosis_codes: Mapped[list[str]] = mapped_column(JSON, default=list)
    payer: Mapped[str | None] = mapped_column(String(120))
    stage: Mapped[str] = mapped_column(String(30), default="intake")
    status: Mapped[str] = mapped_column(String(30), default="agent_working")
    next_action: Mapped[str | None] = mapped_column(Text)
    coverage: Mapped[dict[str, Any] | None] = mapped_column(JSON)  # SPEC-004 summary
    request: Mapped[dict[str, Any] | None] = mapped_column(JSON)  # SPEC-008 PAS bundle, 278 view, letter
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    evidence: Mapped[list["EvidenceItem"]] = relationship(back_populates="case")


class EvidenceItem(TimestampMixin, Base):
    __tablename__ = "evidence_items"
    __table_args__ = (CheckConstraint(_in("source_type", ("fhir", "document", "human")), name="ck_evidence_source"),)

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(200))
    value: Mapped[str] = mapped_column(Text)
    source_type: Mapped[str] = mapped_column(String(20))
    source_ref: Mapped[str] = mapped_column(String(300))  # every fact needs a source
    quote: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))

    case: Mapped[Case] = relationship(back_populates="evidence")


class Requirement(TimestampMixin, Base):
    __tablename__ = "requirements"
    __table_args__ = (CheckConstraint(_in("result", RESULTS), name="ck_requirements_result"),)

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    policy_id: Mapped[str] = mapped_column(String(60))
    text: Mapped[str] = mapped_column(Text)
    result: Mapped[str] = mapped_column(String(10), default="unknown")
    evidence_ids: Mapped[list[int]] = mapped_column(JSON, default=list)
    criterion_id: Mapped[str | None] = mapped_column(String(60))
    rationale: Mapped[str | None] = mapped_column(Text)  # SPEC-007: why met / not met / unknown


class Task(TimestampMixin, Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(40))
    title: Mapped[str] = mapped_column(Text)
    owner: Mapped[str | None] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(20), default="open")
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Review(TimestampMixin, Base):
    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint(_in("gate", GATES), name="ck_reviews_gate"),
        CheckConstraint(_in("decision", DECISIONS), name="ck_reviews_decision"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    gate: Mapped[str] = mapped_column(String(30))
    decision: Mapped[str] = mapped_column(String(20), default="pending")
    reviewer: Mapped[str | None] = mapped_column(String(120))
    comment: Mapped[str | None] = mapped_column(Text)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Submission(TimestampMixin, Base):
    __tablename__ = "submissions"
    __table_args__ = (CheckConstraint(_in("channel", CHANNELS), name="ck_submissions_channel"),)

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    channel: Mapped[str] = mapped_column(String(10))
    idempotency_key: Mapped[str] = mapped_column(String(120), unique=True)  # no double submission
    external_id: Mapped[str | None] = mapped_column(String(120))
    payload_hash: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(30), default="sending")
    receipt_ref: Mapped[str | None] = mapped_column(String(300))


class PayerResponse(TimestampMixin, Base):
    __tablename__ = "payer_responses"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("submissions.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(30))
    review_action_code: Mapped[str | None] = mapped_column(String(10))
    reason: Mapped[str | None] = mapped_column(Text)
    raw_ref: Mapped[str | None] = mapped_column(String(300))


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    node: Mapped[str] = mapped_column(String(40))
    model_role: Mapped[str | None] = mapped_column(String(20))
    model: Mapped[str | None] = mapped_column(String(80))
    tokens_in: Mapped[int] = mapped_column(Integer, default=0)
    tokens_out: Mapped[int] = mapped_column(Integer, default=0)
    cost: Mapped[Decimal] = mapped_column(Numeric(10, 6), default=0)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ToolCall(TimestampMixin, Base):
    __tablename__ = "tool_calls"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    agent_run_id: Mapped[int] = mapped_column(ForeignKey("agent_runs.id", ondelete="CASCADE"), index=True)
    tool: Mapped[str] = mapped_column(String(80))
    input: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    output: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), default="ok")
    latency_ms: Mapped[int | None] = mapped_column(Integer)


class AuditEvent(TimestampMixin, Base):
    """Append-only. The app never updates or deletes these rows."""

    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id"), index=True)
    actor: Mapped[str] = mapped_column(String(80))
    action: Mapped[str] = mapped_column(String(80))
    detail: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    screenshot_ref: Mapped[str | None] = mapped_column(String(300))


class BrowserSession(TimestampMixin, Base):
    __tablename__ = "browser_sessions"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    portal: Mapped[str] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(20), default="running")
    steps: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)


class CaseDocument(TimestampMixin, Base):
    """An outside record added by staff (SPEC-010). Text until a vision model reads PDFs (D-023)."""

    __tablename__ = "case_documents"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    text: Mapped[str] = mapped_column(Text)
    added_by: Mapped[str] = mapped_column(String(120))


@event.listens_for(AgentRun, "before_insert")
def _agent_run_cost(_mapper, _conn, run: AgentRun) -> None:
    """Fill the estimated cost from tokens (D-024), so every agent gets it."""
    if not run.cost:
        from app.llm import estimate_cost
        run.cost = Decimal(str(estimate_cost(run.model, run.tokens_in or 0, run.tokens_out or 0)))
