"""Submit agent: send the approved PAS bundle exactly once, record the payer's answer (SPEC-008)."""

import asyncio
import time
from datetime import UTC, datetime
from decimal import Decimal
from urllib.parse import quote

import httpx
from sqlalchemy import select

from app.config import get_settings
from app.coverage.eligibility import payer_key
from app.db import SessionLocal
from sqlalchemy.orm.attributes import flag_modified

from app.db.models import AgentRun, AuditEvent, Case, EvidenceItem, PayerResponse, Submission, ToolCall
from app.mock_payer.pas import review_action

ACTOR = "submit_agent"
# X12 306 review action -> (stage, status, next action)
RESULT = {
    "A1": ("closed", "approved", None),
    "A4": ("follow_up", "payer_pended", "Answer payer's information request"),
    "A3": ("follow_up", "denied", "Review denial and draft appeal"),
}


def idempotency_key(case_id: str, payload_hash: str) -> str:
    return f"{case_id}:{payload_hash[:16]}"


def _claim_send(case_id: str) -> dict | None:
    """Reserve the submission row before sending. Returns None if not ready or already sent."""
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "submit" or c.status != "agent_working" or not c.request:
            return None
        fu = c.request.get("followup")
        if fu and not fu.get("sent"):
            # SPEC-010: a reply to the payer or an appeal, tied to the first submission's auth ref
            first = s.scalar(select(Submission).where(Submission.case_id == case_id, Submission.external_id.is_not(None))
                             .order_by(Submission.id))
            ev = {e.id: e for e in s.scalars(select(EvidenceItem).where(EvidenceItem.id.in_(fu["evidence_ids"])))}
            payload = {"kind": fu["kind"], "preAuthRef": first.external_id if first else None, "letter": fu["letter"],
                       "attachments": [{"label": e.label, "text": e.quote or e.value, "source": e.source_ref}
                                       for e in ev.values()]}
            phash, op = fu["hash"], "$followup"
        else:
            payload, phash, op = c.request["pas_bundle"], c.request["payload_hash"], "$submit"
        key = idempotency_key(case_id, phash)
        if s.scalar(select(Submission.id).where(Submission.idempotency_key == key)):
            return {"duplicate": True, "key": key}
        sub = Submission(case_id=case_id, channel="pas", idempotency_key=key, payload_hash=phash, status="sending")
        s.add(sub)
        s.commit()  # the unique key now blocks a second send, even from another worker
        return {"duplicate": False, "key": key, "submission_id": sub.id, "payload": payload, "op": op,
                "kind": payload.get("kind", "request") if op == "$followup" else "request", "payer": c.payer}


def _finish(case_id: str, sub_id: int, url: str, resp: dict | None, error: str | None, latency: int, started: datetime,
            kind: str = "request") -> dict:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        sub = s.get(Submission, sub_id)
        run = AgentRun(case_id=case_id, node="submit", started_at=started, ended_at=datetime.now(UTC),
                       latency_ms=latency, cost=Decimal(0))
        s.add(run)
        s.flush()
        if error or resp is None:
            sub.status = "error"
            s.add(ToolCall(agent_run_id=run.id, tool="pas.submit", input={"url": url}, output={"error": error},
                           status="error", latency_ms=latency))
            c.status, c.next_action = "needs_review", "Submission failed: retry or check the payer"
            summary = {"error": error, "agent_run_id": run.id}
            s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="submission.failed", detail=summary))
            s.commit()
            return summary

        code, display, reason = review_action(resp)
        sub.status, sub.external_id, sub.receipt_ref = "accepted", resp.get("preAuthRef"), resp.get("id")
        s.add(PayerResponse(submission_id=sub.id, status=display, review_action_code=code, reason=reason,
                            raw_ref=f"ClaimResponse/{resp.get('id')}"))
        s.add(ToolCall(agent_run_id=run.id, tool="pas.submit", input={"url": url, "idempotency_key": sub.idempotency_key},
                       output={"review_action": code, "display": display, "reason": reason,
                               "preAuthRef": resp.get("preAuthRef")}, latency_ms=latency))
        if kind == "request":
            c.stage, c.status, c.next_action = RESULT.get(code, RESULT["A4"])
        else:  # after a reply or an appeal the payer's answer is final in this demo
            c.stage, c.status, c.next_action = "closed", ("approved" if code == "A1" else "denied"), None
            c.request = {**c.request, "followup": {**c.request["followup"], "sent": True}}
            flag_modified(c, "request")
        summary = {"channel": "pas", "kind": kind, "review_action": code, "display": display, "reason": reason,
                   "preAuthRef": resp.get("preAuthRef"), "agent_run_id": run.id}
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="submission.sent",
                         detail={"channel": "pas", "kind": kind, "idempotency_key": sub.idempotency_key, "url": url}))
        s.add(AuditEvent(case_id=case_id, actor="payer", action="payer.responded", detail=summary))
        s.commit()
        return summary


async def run_case(case_id: str) -> dict | None:
    claim = await asyncio.to_thread(_claim_send, case_id)
    if claim is None:
        return None
    if claim["duplicate"]:
        return {"duplicate": True, "idempotency_key": claim["key"]}

    started = datetime.now(UTC)
    url = f"{get_settings().pas_base_url}/{quote((payer_key(claim['payer']) or 'unknown').lower().replace(' ', '-'))}/Claim/{claim['op']}"
    t0 = time.monotonic()
    resp = error = None
    try:
        async with httpx.AsyncClient(timeout=30) as http:
            r = await http.post(url, json=claim["payload"], headers={"Content-Type": "application/fhir+json"})
            r.raise_for_status()
            resp = r.json()
    except Exception as e:  # noqa: BLE001
        error = str(e)[:200]
    latency = int((time.monotonic() - t0) * 1000)
    return await asyncio.to_thread(_finish, case_id, claim["submission_id"], url, resp, error, latency, started,
                                   claim["kind"])
