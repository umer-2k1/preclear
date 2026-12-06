"""Staff add an outside record; the extract model reads it like a chart note (SPEC-010, D-023)."""

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import delete, select

from app.db import SessionLocal
from app.db.models import AgentRun, AuditEvent, Case, CaseDocument, EvidenceItem, Requirement, Task, ToolCall
from app.evidence.extract import extract_note
from app.evidence.notes import Note


class DocumentError(RuntimeError):
    pass


def _save_doc(case_id: str, title: str, text: str, added_by: str) -> int:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None:
            raise DocumentError(f"case {case_id} not found")
        if c.stage == "closed":
            raise DocumentError(f"case {case_id} is closed")
        doc = CaseDocument(case_id=case_id, title=title, text=text, added_by=added_by)
        s.add(doc)
        s.flush()
        s.add(AuditEvent(case_id=case_id, actor=added_by, action="document.added",
                         detail={"document_id": doc.id, "title": title, "chars": len(text)}))
        s.commit()
        return doc.id


def _apply(case_id: str, doc_id: int, note: Note, facts: list, dropped: int, call) -> dict:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        started = datetime.now(UTC)
        run = AgentRun(case_id=case_id, node="evidence", model_role="extract", model=call.model,
                       tokens_in=call.tokens_in, tokens_out=call.tokens_out, cost=Decimal(0),
                       started_at=started, ended_at=started, latency_ms=call.latency_ms)
        s.add(run)
        s.flush()
        s.add(ToolCall(agent_run_id=run.id, tool="llm.extract", input={"note": note.ref, "title": note.title},
                       output={"kept": len(facts), "dropped": dropped, "model": call.model,
                               "facts": [{"label": f.label, "value": f.value} for f in facts],
                               "reasoning": call.reasoning},
                       status="error" if call.error else "ok", latency_ms=call.latency_ms))
        s.add_all(EvidenceItem(case_id=case_id, label=f.label, value=f.value, source_type=f.source_type,
                               source_ref=f.source_ref, quote=f.quote, confidence=Decimal(str(f.confidence)))
                  for f in facts)
        moved_to = None
        if c.status == "missing_records" and facts:
            for t in s.scalars(select(Task).where(Task.case_id == case_id, Task.status == "open")):
                t.status = "done"
            if c.stage == "follow_up":
                c.status, c.next_action, moved_to = "agent_working", "Draft payer follow-up", "follow_up"
            else:
                s.execute(delete(Requirement).where(Requirement.case_id == case_id))  # derived; re-checked next run
                c.stage, c.status, c.next_action, moved_to = "policy_match", "agent_working", "Re-check payer policy", "policy_match"
        summary = {"fhir_facts": 0, "note_facts": len(facts), "notes": 1, "dropped": dropped,
                   "errors": [call.error] if call.error else [], "agent_run_id": run.id,
                   "document_id": doc_id, "moved_to": moved_to}
        s.add(AuditEvent(case_id=case_id, actor="evidence_agent", action="evidence.collected", detail=summary))
        s.commit()
        return summary


async def add_document(case_id: str, title: str, text: str, added_by: str) -> dict:
    import asyncio

    doc_id = await asyncio.to_thread(_save_doc, case_id, title, text, added_by)
    note = Note(f"upload:CaseDocument/{doc_id}", title, None, text)
    result, call = await extract_note(note, f"preclear-{case_id}-evidence")
    return await asyncio.to_thread(_apply, case_id, doc_id, note, result.facts, result.dropped, call)
