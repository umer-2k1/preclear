"""Facts from structured FHIR resources (SPEC-005). Pure functions."""

from dataclasses import dataclass
from typing import Any

@dataclass
class Fact:
    label: str
    value: str
    source_type: str  # fhir | document | human
    source_ref: str
    quote: str | None = None
    confidence: float = 1.0


def _coding_text(concept: dict[str, Any]) -> str:
    codings = concept.get("coding") or []
    code = next((c.get("code") for c in codings if c.get("code")), None)
    text = concept.get("text") or next((c.get("display") for c in codings if c.get("display")), None)
    return " ".join(x for x in (code, text) if x) or "unknown"


def condition_facts(source: str, conditions: list[dict[str, Any]]) -> list[Fact]:
    """One 'Diagnosis' fact per active condition."""
    out = []
    for c in conditions:
        status = ((c.get("clinicalStatus") or {}).get("coding") or [{}])[0].get("code")
        if status not in (None, "active", "recurrence", "relapse"):
            continue
        out.append(Fact("Diagnosis", _coding_text(c.get("code") or {}), "fhir", f"{source}:Condition/{c['id']}"))
    return out


def order_facts(source: str, order: dict[str, Any]) -> list[Fact]:
    """The ordered service and who ordered it. Order notes are not evidence."""
    ref = f"{source}:ServiceRequest/{order['id']}"
    out = [Fact("Ordered service", _coding_text(order.get("code") or {}), "fhir", ref)]
    requester = (order.get("requester") or {}).get("display")
    if requester:
        out.append(Fact("Ordering provider", requester, "fhir", ref))
    return out
