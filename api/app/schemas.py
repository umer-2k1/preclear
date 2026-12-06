"""API response models. Kept apart from DB models so the API shape is explicit."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class _Orm(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CaseOut(_Orm):
    id: str
    source_order_ref: str
    patient_ref: str
    patient_name: str | None
    service_code: str
    service_display: str | None
    diagnosis_codes: list[str]
    payer: str | None
    stage: str
    status: str
    next_action: str | None
    coverage: dict[str, Any] | None = None
    request: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class EvidenceOut(_Orm):
    id: int
    label: str
    value: str
    source_type: str
    source_ref: str
    quote: str | None


class AuditEventOut(_Orm):
    id: int
    case_id: str
    actor: str
    action: str
    detail: dict[str, Any]
    created_at: datetime


class RequirementOut(_Orm):
    id: int
    policy_id: str
    criterion_id: str | None
    text: str
    result: Literal["met", "not_met", "unknown"]
    evidence_ids: list[int]
    rationale: str | None


class TaskOut(_Orm):
    id: int
    kind: str
    title: str
    owner: str | None
    status: str


class CaseDetailOut(CaseOut):
    evidence: list[EvidenceOut]
    audit: list[AuditEventOut]
    requirements: list[RequirementOut] = []
    tasks: list[TaskOut] = []


class ScanRequest(BaseModel):
    source: Literal["epic", "hapi"]


class ScanResultOut(BaseModel):
    order_ref: str
    outcome: Literal["created", "duplicate", "skipped", "error"]
    case_id: str | None = None
    reason: str | None = None
    service: str | None = None


class ScanOut(BaseModel):
    source: str
    created: int
    duplicate: int
    skipped: int
    error: int
    results: list[ScanResultOut]
