"""Scan a FHIR source for orders and create cases (SPEC-003)."""

import asyncio
from dataclasses import asdict, dataclass
from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.db.models import AuditEvent, Case
from app.fhir.sources import FhirSource, entries
from app.intake.mapping import CaseDraft, Skip, map_order

Outcome = Literal["created", "duplicate", "skipped", "error"]


@dataclass
class ScanResult:
    order_ref: str
    outcome: Outcome
    case_id: str | None = None
    reason: str | None = None
    service: str | None = None


def _save(draft: CaseDraft, source: str) -> tuple[Outcome, str]:
    """Create the case and its audit event in one transaction. Idempotent on order ref."""
    with SessionLocal() as s:
        existing = s.scalar(select(Case.id).where(Case.source_order_ref == draft.source_order_ref))
        if existing:
            return "duplicate", existing
        case = Case(
            **asdict(draft),
            stage="coverage",
            status="agent_working",
            next_action="Check eligibility",
        )
        s.add(case)
        s.flush()
        s.add(AuditEvent(
            case_id=case.id,
            actor="intake_agent",
            action="intake.case_created",
            detail={"source": source, "order": draft.source_order_ref, "service": draft.service_code},
        ))
        s.commit()
        return "created", case.id


async def scan(source: FhirSource) -> list[ScanResult]:
    results: list[ScanResult] = []
    for pid in await source.patient_ids():
        try:
            orders = entries(await source.get("ServiceRequest", {"patient": pid}), "ServiceRequest")
            if not orders:
                continue
            patient = await source.get(f"Patient/{pid}")
            coverages = entries(await source.get("Coverage", {"patient": pid}), "Coverage")
        except Exception as e:  # noqa: BLE001 - one bad patient must not stop the scan
            results.append(ScanResult(f"{source.name}:Patient/{pid}", "error", reason=str(e)[:200]))
            continue

        for order in orders:
            ref = f"{source.name}:ServiceRequest/{order['id']}"
            mapped = map_order(source.name, order, patient, coverages)
            if isinstance(mapped, Skip):
                results.append(ScanResult(ref, "skipped", reason=mapped.reason))
                continue
            outcome, case_id = await asyncio.to_thread(_save, mapped, source.name)
            results.append(ScanResult(ref, outcome, case_id=case_id, service=mapped.service_display))
    return results


async def ingest_order(source: FhirSource, order_id: str) -> ScanResult:
    """Intake for one known order (a doctor just signed it). Reads by id, so search index lag does not matter."""
    ref = f"{source.name}:ServiceRequest/{order_id}"
    try:
        order = await source.get(f"ServiceRequest/{order_id}")
        pid = ((order.get("subject") or {}).get("reference") or "").split("/")[-1]
        patient = await source.get(f"Patient/{pid}")
        coverages = entries(await source.get("Coverage", {"patient": pid}), "Coverage")
    except Exception as e:  # noqa: BLE001
        return ScanResult(ref, "error", reason=str(e)[:200])
    mapped = map_order(source.name, order, patient, coverages)
    if isinstance(mapped, Skip):
        return ScanResult(ref, "skipped", reason=mapped.reason)
    outcome, case_id = await asyncio.to_thread(_save, mapped, source.name)
    return ScanResult(ref, outcome, case_id=case_id, service=mapped.service_display)


def list_cases(s: Session) -> list[Case]:
    return list(s.scalars(select(Case).order_by(Case.created_at.desc())))
