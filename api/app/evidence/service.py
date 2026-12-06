"""Evidence agent: read the chart, extract grounded facts, save them (SPEC-005)."""

import asyncio
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import select

from app.db import SessionLocal
from app.db.models import AgentRun, AuditEvent, Case, EvidenceItem, Task, ToolCall
from app.evidence.extract import extract_note
from app.evidence.facts import Fact, condition_facts, order_facts
from app.evidence.notes import read_notes
from app.fhir.sources import FhirSource, entries, get_source

ACTOR = "evidence_agent"


@dataclass
class Trace:
    """Tool calls made during one run, saved with the agent run."""
    calls: list[dict[str, Any]] = field(default_factory=list)
    model: str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    started: datetime = field(default_factory=lambda: datetime.now(UTC))

    async def fhir(self, src: FhirSource, path: str, params: dict | None = None) -> dict:
        t0 = time.monotonic()
        status, out = "ok", None
        try:
            out = await src.get(path, params)
            return out
        except Exception:
            status = "error"
            raise
        finally:
            n = len((out or {}).get("entry", [])) if out and out.get("resourceType") == "Bundle" else None
            self.calls.append({"tool": f"fhir.read:{path.split('/')[0]}", "input": {"path": path, "params": params or {}},
                               "output": {"entries": n} if n is not None else {"resource": path},
                               "status": status, "latency_ms": int((time.monotonic() - t0) * 1000)})


def _pending(case_id: str) -> tuple[str, str] | None:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "evidence" or c.status != "agent_working":
            return None
        return c.source_order_ref, c.patient_ref


async def _collect(case_id: str, order_ref: str, patient_ref: str, tr: Trace) -> tuple[list[Fact], int, int, list[str]]:
    source_name, order_path = order_ref.split(":", 1)
    pid = patient_ref.split("/")[-1]
    src = get_source(source_name)
    try:
        order = await tr.fhir(src, order_path)
        conds = entries(await tr.fhir(src, "Condition", {"patient": pid}), "Condition")
        docs = entries(await tr.fhir(src, "DocumentReference", {"patient": pid}), "DocumentReference")
    finally:
        await src.aclose()

    facts = order_facts(source_name, order) + condition_facts(source_name, conds)
    notes = read_notes(source_name, docs)
    results = await asyncio.gather(*(extract_note(n, f"preclear-{case_id}-evidence") for n in notes))

    dropped, errors = 0, []
    for note, (res, call) in zip(notes, results, strict=True):
        facts += res.facts
        dropped += res.dropped
        tr.model = call.model or tr.model
        tr.tokens_in += call.tokens_in
        tr.tokens_out += call.tokens_out
        if call.error:
            errors.append(f"{note.ref}: {call.error}")
        tr.calls.append({"tool": "llm.extract", "input": {"note": note.ref, "title": note.title},
                         "output": {"kept": len(res.facts), "dropped": res.dropped, "model": call.model,
                                    "facts": [{"label": f.label, "value": f.value} for f in res.facts],
                                    "reasoning": call.reasoning},
                         "status": "error" if call.error else "ok", "latency_ms": call.latency_ms})
    return facts, len(notes), dropped, errors


def _save(case_id: str, facts: list[Fact], n_notes: int, dropped: int, errors: list[str], tr: Trace) -> dict:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "evidence" or c.status != "agent_working":
            return {}
        run = AgentRun(case_id=case_id, node="evidence", model_role="extract", model=tr.model,
                       tokens_in=tr.tokens_in, tokens_out=tr.tokens_out, cost=Decimal(0),
                       started_at=tr.started, ended_at=datetime.now(UTC),
                       latency_ms=int((datetime.now(UTC) - tr.started).total_seconds() * 1000))
        s.add(run)
        s.flush()
        s.add_all(ToolCall(agent_run_id=run.id, **call) for call in tr.calls)
        s.add_all(EvidenceItem(case_id=case_id, label=f.label, value=f.value, source_type=f.source_type,
                               source_ref=f.source_ref, quote=f.quote, confidence=Decimal(str(f.confidence)))
                  for f in facts)
        if n_notes:
            c.stage, c.status, c.next_action = "policy_match", "agent_working", "Match payer policy"
        else:
            c.status, c.next_action = "missing_records", "Get clinical notes"
            s.add(Task(case_id=case_id, kind="request_records", title="Request clinical notes from clinic"))
        summary = {
            "fhir_facts": sum(f.source_type == "fhir" for f in facts),
            "note_facts": sum(f.source_type == "document" for f in facts),
            "notes": n_notes, "dropped": dropped, "errors": errors, "agent_run_id": run.id,
        }
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="evidence.collected", detail=summary))
        s.commit()
        return summary


async def run_case(case_id: str) -> dict | None:
    pending = await asyncio.to_thread(_pending, case_id)
    if pending is None:
        return None
    tr = Trace()
    facts, n_notes, dropped, errors = await _collect(case_id, *pending, tr)
    return await asyncio.to_thread(_save, case_id, facts, n_notes, dropped, errors, tr)


def waiting_case_ids() -> list[str]:
    with SessionLocal() as s:
        return list(s.scalars(select(Case.id).where(Case.stage == "evidence", Case.status == "agent_working")))


async def run_all() -> dict[str, dict | None]:
    ids = await asyncio.to_thread(waiting_case_ids)
    results = await asyncio.gather(*(run_case(i) for i in ids), return_exceptions=True)
    return {i: (r if not isinstance(r, Exception) else {"error": str(r)[:200]}) for i, r in zip(ids, results, strict=True)}
