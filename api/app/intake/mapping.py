"""Pure FHIR -> case mapping. No I/O, so it is easy to test."""

from dataclasses import dataclass, field
from typing import Any

CPT_SYSTEMS = ("http://www.ama-assn.org/go/cpt", "urn:oid:2.16.840.1.113883.6.12")
ICD10_SYSTEMS = ("http://hl7.org/fhir/sid/icd-10-cm", "http://hl7.org/fhir/sid/icd-10", "urn:oid:2.16.840.1.113883.6.90")
LAB_CATEGORY_CODES = {"108252007", "laboratory", "lab"}
OPEN_STATUSES = {"active", "on-hold", "draft"}


@dataclass
class CaseDraft:
    source_order_ref: str
    patient_ref: str
    patient_name: str | None
    service_code: str
    service_display: str | None
    diagnosis_codes: list[str] = field(default_factory=list)
    payer: str | None = None


@dataclass
class Skip:
    reason: str


def _codings(concept: dict[str, Any] | None) -> list[dict[str, Any]]:
    return (concept or {}).get("coding") or []


def _text(concept: dict[str, Any] | None) -> str | None:
    if not concept:
        return None
    return concept.get("text") or next((c.get("display") for c in _codings(concept) if c.get("display")), None)


def is_lab(order: dict[str, Any]) -> bool:
    for cat in order.get("category") or []:
        words = {str(c.get("code", "")).lower() for c in _codings(cat)} | {(_text(cat) or "").lower()}
        if words & LAB_CATEGORY_CODES or any("laboratory" in w for w in words):
            return True
    return False


def cpt_code(order: dict[str, Any]) -> str | None:
    for c in _codings(order.get("code")):
        if c.get("system") in CPT_SYSTEMS and c.get("code"):
            return str(c["code"])
    return None


def diagnosis_codes(order: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for reason in order.get("reasonCode") or []:
        for c in _codings(reason):
            if c.get("system") in ICD10_SYSTEMS and c.get("code"):
                out.append(str(c["code"]))
    return out


def patient_name(patient: dict[str, Any] | None) -> str | None:
    if not patient:
        return None
    for n in patient.get("name") or []:
        if n.get("text"):
            return n["text"]
        parts = [*(n.get("given") or []), n.get("family") or ""]
        joined = " ".join(p for p in parts if p).strip()
        if joined:
            return joined
    return None


def payer_name(coverages: list[dict[str, Any]]) -> str | None:
    """First active coverage's payer, with plan name if present. None means unknown."""
    for cov in coverages:
        if cov.get("status") not in (None, "active"):
            continue
        payor = next((p.get("display") for p in cov.get("payor") or [] if p.get("display")), None)
        plan = next((c.get("name") for c in cov.get("class") or [] if c.get("name")), None)
        if payor:
            return f"{payor} {plan}".strip() if plan else payor
    return None


def map_order(
    source: str,
    order: dict[str, Any],
    patient: dict[str, Any] | None,
    coverages: list[dict[str, Any]],
) -> CaseDraft | Skip:
    if order.get("status") not in OPEN_STATUSES:
        return Skip(f"order not open (status {order.get('status')})")
    if is_lab(order):
        return Skip("lab order, prior auth not applicable")

    display = _text(order.get("code"))
    code = cpt_code(order) or (display or "unknown")[:20]
    subject = (order.get("subject") or {}).get("reference") or ""
    return CaseDraft(
        source_order_ref=f"{source}:ServiceRequest/{order['id']}",
        patient_ref=f"{source}:{subject}",
        patient_name=patient_name(patient),
        service_code=code,
        service_display=display,
        diagnosis_codes=diagnosis_codes(order),
        payer=payer_name(coverages),
    )
