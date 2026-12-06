"""Coverage agent: one Stedi eligibility check per case, then decide (SPEC-004)."""

import asyncio
from dataclasses import asdict
from datetime import UTC, datetime

from sqlalchemy import select

from app.coverage.eligibility import Eligibility, build_270, parse_271, payer_key
from app.coverage.rules import CoverageDecision, decide
from app.db import SessionLocal
from app.db.models import AuditEvent, Case, Review
from app.integrations.stedi import StediClient

ACTOR = "coverage_agent"
OUTCOME = {
    "required": ("evidence", "agent_working", "Gather clinical evidence"),
    "not_required": ("closed", "no_auth_needed", None),
    "unknown": ("coverage", "needs_review", "Confirm coverage"),
}


def _pending(case_id: str) -> tuple[str | None, str, int] | None:
    """(payer, cpt, case number) when the case still waits for coverage, else None."""
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "coverage" or c.status != "agent_working":
            return None
        return c.payer, c.service_code, int(c.id.split("-")[-1])


def _apply(case_id: str, d: CoverageDecision, elig: Eligibility | None, error: str | None, request: dict | None) -> dict:
    stage, status, next_action = OUTCOME[d.decision]
    summary = {
        "decision": d.decision,
        "reason": d.reason,
        "rule_source": d.rule_source,
        "active": elig.active if elig else None,
        "plan": elig.plan if elig else None,
        "payer_name": elig.payer_name if elig else None,
        "member_id": elig.member_id if elig else None,
        "pa_hints": elig.pa_hints if elig else [],
        "stedi_control_number": request["controlNumber"] if request else None,
        "test_member": bool(request),
        "checked_at": datetime.now(UTC).isoformat(),
    }
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "coverage" or c.status != "agent_working":
            return summary  # someone else got here first
        if request:
            s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="coverage.eligibility_checked", detail={
                "clearinghouse": "stedi",
                "trading_partner": request["tradingPartnerServiceId"],
                "control_number": request["controlNumber"],
                "error": error,
                "eligibility": asdict(elig) if elig else None,
            }))
        c.stage, c.status, c.next_action, c.coverage = stage, status, next_action, summary
        if d.decision == "unknown":
            s.add(Review(case_id=case_id, gate="coverage_unknown", comment=d.reason))
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="coverage.decided",
                         detail={"decision": d.decision, "reason": d.reason, "rule_source": d.rule_source}))
        s.commit()
    return summary


async def run_case(case_id: str, stedi: StediClient | None = None) -> dict | None:
    """Returns the coverage summary, or None when the case is not waiting for coverage."""
    pending = await asyncio.to_thread(_pending, case_id)
    if pending is None:
        return None
    payer, cpt, number = pending

    elig = error = request = None
    key = payer_key(payer)
    if key:
        request = build_270(key, f"{number:09d}")
        client = stedi or StediClient()
        try:
            elig = parse_271(await client.eligibility(request))
        except Exception as e:  # noqa: BLE001 - a failed check becomes "unknown", never "no"
            error = str(e)[:200]
        finally:
            if stedi is None:
                await client.aclose()

    d = decide(payer, cpt, elig, error)
    return await asyncio.to_thread(_apply, case_id, d, elig, error, request)


def waiting_case_ids() -> list[str]:
    with SessionLocal() as s:
        return list(s.scalars(select(Case.id).where(Case.stage == "coverage", Case.status == "agent_working")))


async def run_all() -> dict[str, dict]:
    stedi = StediClient()
    try:
        out = {}
        for cid in await asyncio.to_thread(waiting_case_ids):
            out[cid] = await run_case(cid, stedi)
        return out
    finally:
        await stedi.aclose()
