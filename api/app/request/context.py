"""Everything the request builders need, in one plain object (SPEC-008)."""

from dataclasses import dataclass, field


@dataclass
class Support:
    """One met criterion and the evidence behind it."""
    criterion: str
    evidence_label: str
    evidence_value: str
    quote: str | None
    source_ref: str


@dataclass
class RequestContext:
    case_id: str
    patient_id: str
    patient_name: str
    birth_date: str | None
    gender: str | None
    member_id: str | None
    payer: str
    requester: str | None
    cpt: str
    service: str
    icd10: list[str]
    created: str  # ISO date
    supports: list[Support] = field(default_factory=list)
