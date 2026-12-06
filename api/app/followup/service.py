"""Follow-up agent: answer a pended request or appeal a denial, then stop at the gate (SPEC-010)."""

import asyncio
import hashlib
import json
import time
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm.attributes import flag_modified

from app.db import SessionLocal
from app.db.models import AgentRun, AuditEvent, Case, EvidenceItem, PayerResponse, Review, Submission, Task, ToolCall
from app.followup.draft import Draft, messages_for, parse_draft
from app.llm import complete

ACTOR = "followup_agent"
READY = ("agent_working", "payer_pended", "denied")  # a payer answer starts the follow-up


def _load(case_id: str) -> dict | None:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "follow_up" or c.status not in READY:
            return None
        last = s.scalar(select(PayerResponse).join(Submission, Submission.id == PayerResponse.submission_id)
                        .where(Submission.case_id == case_id).order_by(PayerResponse.id.desc()))
        if last is None:
            return None
        kind = "appeal" if last.review_action_code == "A3" else "info_reply"
        ev = s.scalars(select(EvidenceItem).where(EvidenceItem.case_id == case_id).order_by(EvidenceItem.id)).all()
        return {"kind": kind, "reason": last.reason or last.status,
                "case": {"patient": c.patient_name, "service": c.service_display, "cpt": c.service_code,
                         "payer": c.payer, "icd10": c.diagnosis_codes},
                "evidence": [{"id": e.id, "label": e.label, "value": e.value, "quote": e.quote} for e in ev]}


async def _draft(case_id: str, d: dict) -> tuple[Draft, dict]:
    call = {"model": None, "tokens_in": 0, "tokens_out": 0, "reasoning": None, "error": None}
    t0 = time.monotonic()
    try:
        resp = await complete("reasoning", messages_for(d["kind"], d["reason"], d["case"], d["evidence"]),
                              session=f"preclear-{case_id}-followup", temperature=0,
                              response_format={"type": "json_object"})
        msg, usage = resp.choices[0].message, getattr(resp, "usage", None)
        call.update(model=getattr(resp, "model", None), tokens_in=getattr(usage, "prompt_tokens", 0) or 0,
                    tokens_out=getattr(usage, "completion_tokens", 0) or 0,
                    reasoning=(getattr(msg, "reasoning_content", None) or "")[:2000] or None)
        draft = parse_draft(msg.content, {e["id"] for e in d["evidence"]})
    except Exception as e:  # noqa: BLE001 - no draft means a person looks at it
        call["error"] = str(e)[:200]
        draft = Draft(False, [], "", "The model could not draft a reply.")
    call["latency_ms"] = int((time.monotonic() - t0) * 1000)
    return draft, call


def _save(case_id: str, d: dict, draft: Draft, call: dict, started: datetime) -> dict:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "follow_up" or c.status not in READY:
            return {}
        run = AgentRun(case_id=case_id, node="follow_up", model_role="reasoning", model=call["model"],
                       tokens_in=call["tokens_in"], tokens_out=call["tokens_out"], cost=Decimal(0),
                       started_at=started, ended_at=datetime.now(UTC), latency_ms=call["latency_ms"])
        s.add(run)
        s.flush()
        s.add(ToolCall(agent_run_id=run.id, tool="llm.followup",
                       input={"kind": d["kind"], "payer_reason": d["reason"], "evidence": len(d["evidence"])},
                       output={"addressed": draft.addressed, "evidence_ids": draft.evidence_ids,
                               "explanation": draft.explanation, "model": call["model"], "reasoning": call["reasoning"]},
                       status="error" if call["error"] else "ok", latency_ms=call["latency_ms"]))
        if draft.addressed:
            followup = {"kind": d["kind"], "reason": d["reason"], "letter": draft.letter,
                        "evidence_ids": draft.evidence_ids, "sent": False, "drafted_at": datetime.now(UTC).isoformat()}
            followup["hash"] = hashlib.sha256(json.dumps(followup, sort_keys=True).encode()).hexdigest()
            c.request = {**(c.request or {}), "followup": followup}
            flag_modified(c, "request")
            c.status = "needs_review"
            c.next_action = "Approve appeal" if d["kind"] == "appeal" else "Approve reply to payer"
            s.add(Review(case_id=case_id, gate=d["kind"], comment=f"Payer: {d['reason']}"))
        else:
            c.status, c.next_action = "missing_records", "Add records the payer asked for"
            s.add(Task(case_id=case_id, kind="payer_records", owner="clinic",
                       title=f"Get records for payer: {d['reason']}"))
        summary = {"kind": d["kind"], "reason": d["reason"], "addressed": draft.addressed,
                   "evidence_ids": draft.evidence_ids, "explanation": draft.explanation, "agent_run_id": run.id}
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="followup.drafted", detail=summary))
        s.commit()
        return summary


async def run_case(case_id: str) -> dict | None:
    d = await asyncio.to_thread(_load, case_id)
    if d is None:
        return None
    started = datetime.now(UTC)
    draft, call = await _draft(case_id, d)
    return await asyncio.to_thread(_save, case_id, d, draft, call, started)
