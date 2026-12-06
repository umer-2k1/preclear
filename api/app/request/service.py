"""Prepare agent: build the request, write the letter, stop at the approval gate (SPEC-008)."""

import asyncio
import hashlib
import json
import time
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select

from app.db import SessionLocal
from app.db.models import AgentRun, AuditEvent, Case, EvidenceItem, Requirement, Review, ToolCall
from app.evidence.service import Trace
from app.fhir.sources import entries, get_source
from app.llm import complete
from app.request.context import RequestContext, Support
from app.request.letter import messages_for
from app.request.pas import build_bundle
from app.request.x12 import build_278

ACTOR = "prepare_agent"


def payload_hash(bundle: dict) -> str:
    return hashlib.sha256(json.dumps(bundle, sort_keys=True).encode()).hexdigest()


def _load(case_id: str) -> dict | None:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "prepare" or c.status != "agent_working":
            return None
        ev = {e.id: e for e in s.scalars(select(EvidenceItem).where(EvidenceItem.case_id == case_id))}
        supports = []
        for r in s.scalars(select(Requirement).where(Requirement.case_id == case_id, Requirement.result == "met")
                           .order_by(Requirement.id)):
            for eid in r.evidence_ids[:2]:  # the two strongest citations per criterion are enough
                e = ev.get(eid)
                if e:
                    supports.append(Support(r.text, e.label, e.value, e.quote, e.source_ref))
        return {"order_ref": c.source_order_ref, "patient_ref": c.patient_ref, "name": c.patient_name or "Unknown",
                "payer": c.payer or "Unknown payer", "cpt": c.service_code, "service": c.service_display or c.service_code,
                "icd10": list(c.diagnosis_codes or []), "supports": supports}


async def _context(case_id: str, d: dict, tr: Trace) -> RequestContext:
    source_name, order_path = d["order_ref"].split(":", 1)
    pid = d["patient_ref"].split("/")[-1]
    src = get_source(source_name)
    try:
        patient = await tr.fhir(src, f"Patient/{pid}")
        coverages = entries(await tr.fhir(src, "Coverage", {"patient": pid}), "Coverage")
        order = await tr.fhir(src, order_path)
    finally:
        await src.aclose()
    return RequestContext(
        case_id=case_id, patient_id=pid, patient_name=d["name"], birth_date=patient.get("birthDate"),
        gender=patient.get("gender"), member_id=(coverages[0].get("subscriberId") if coverages else None),
        payer=d["payer"], requester=(order.get("requester") or {}).get("display"), cpt=d["cpt"],
        service=d["service"], icd10=d["icd10"], created=datetime.now(UTC).date().isoformat(), supports=d["supports"],
    )


async def _letter(case_id: str, ctx: RequestContext, tr: Trace) -> str | None:
    t0 = time.monotonic()
    status, out = "ok", {}
    text = None
    try:
        resp = await complete("reasoning", messages_for(ctx), session=f"preclear-{case_id}-prepare", temperature=0.2)
        text = (resp.choices[0].message.content or "").strip() or None
        usage = getattr(resp, "usage", None)
        tr.model = getattr(resp, "model", None)
        tr.tokens_in += getattr(usage, "prompt_tokens", 0) or 0
        tr.tokens_out += getattr(usage, "completion_tokens", 0) or 0
        out = {"model": tr.model, "words": len((text or "").split()),
               "reasoning": (getattr(resp.choices[0].message, "reasoning_content", None) or "")[:2000] or None}
    except Exception as e:  # noqa: BLE001 - no letter is fine; the bundle still carries the evidence
        status, out = "error", {"error": str(e)[:200]}
    tr.calls.append({"tool": "llm.letter", "input": {"criteria_met": len(ctx.supports)}, "output": out,
                     "status": status, "latency_ms": int((time.monotonic() - t0) * 1000)})
    return text


def _save(case_id: str, request: dict, tr: Trace) -> dict:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "prepare" or c.status != "agent_working":
            return {}
        run = AgentRun(case_id=case_id, node="prepare", model_role="reasoning", model=tr.model,
                       tokens_in=tr.tokens_in, tokens_out=tr.tokens_out, cost=Decimal(0), started_at=tr.started,
                       ended_at=datetime.now(UTC),
                       latency_ms=int((datetime.now(UTC) - tr.started).total_seconds() * 1000))
        s.add(run)
        s.flush()
        s.add(ToolCall(agent_run_id=run.id, tool="request.build_pas",
                       input={"cpt": c.service_code, "supports": request["supports"]},
                       output={"resources": len(request["pas_bundle"]["entry"]), "payload_hash": request["payload_hash"][:12]}))
        s.add_all(ToolCall(agent_run_id=run.id, **call) for call in tr.calls)
        c.request = request
        c.stage, c.status, c.next_action = "human_review", "needs_review", "Approve submission"
        s.add(Review(case_id=case_id, gate="submit", comment="Approve the PAS request before it is sent."))
        summary = {"supports": request["supports"], "letter": bool(request["letter"]),
                   "payload_hash": request["payload_hash"][:12], "agent_run_id": run.id}
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="request.prepared", detail=summary))
        s.commit()
        return summary


async def run_case(case_id: str) -> dict | None:
    d = await asyncio.to_thread(_load, case_id)
    if d is None:
        return None
    tr = Trace()
    ctx = await _context(case_id, d, tr)
    bundle = build_bundle(ctx)
    request = {
        "pas_bundle": bundle,
        "x12_278": build_278(ctx),
        "letter": await _letter(case_id, ctx, tr),
        "payload_hash": payload_hash(bundle),
        "supports": len(ctx.supports),
        "prepared_at": datetime.now(UTC).isoformat(),
    }
    return await asyncio.to_thread(_save, case_id, request, tr)
