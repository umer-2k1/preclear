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

from app.browser.agent import submit_on_portal
from app.workflow import live
from app.browser.form import portal_form
from app.db.models import AgentRun, AuditEvent, BrowserSession, Case, EvidenceItem, PayerResponse, Submission, ToolCall
from app.mock_payer.pas import review_action

ACTOR = "submit_agent"
# X12 306 review action -> (stage, status, next action)
RESULT = {
    "A1": ("schedule", "agent_working", "Book the procedure"),  # the scheduling agent runs next (SPEC-013)
    "A4": ("follow_up", "payer_pended", "Answer payer's information request"),
    "A3": ("follow_up", "denied", "Review denial and draft appeal"),
}


# Payers with no PAS API: the browser agent uses their provider portal (SPEC-009, D-025).
PORTAL_PAYERS = {"Northwind Health": "northwind"}


def channel_for(payer: str | None) -> str:
    return "portal" if payer_key(payer) in PORTAL_PAYERS else "pas"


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
        channel = "pas" if op == "$followup" else channel_for(c.payer)
        sub = Submission(case_id=case_id, channel=channel, idempotency_key=key, payload_hash=phash, status="sending")
        s.add(sub)
        s.commit()  # the unique key now blocks a second send, even from another worker
        return {"duplicate": False, "key": key, "submission_id": sub.id, "payload": payload, "op": op,
                "kind": payload.get("kind", "request") if op == "$followup" else "request", "payer": c.payer,
                "channel": channel, "request": c.request, "coverage": c.coverage}


def _finish(case_id: str, sub_id: int, url: str, answer: dict | None, error: str | None, latency: int, started: datetime,
            kind: str = "request", channel: str = "pas") -> dict:
    """`answer` = {code, display, reason, preAuthRef, receipt} from the PAS API or the portal page."""
    tool = "portal.submit" if channel == "portal" else "pas.submit"
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        sub = s.get(Submission, sub_id)
        run = AgentRun(case_id=case_id, node="submit", started_at=started, ended_at=datetime.now(UTC),
                       latency_ms=latency, cost=Decimal(0))
        s.add(run)
        s.flush()
        if error or answer is None:
            sub.status = "error"
            s.add(ToolCall(agent_run_id=run.id, tool=tool, input={"url": url}, output={"error": error},
                           status="error", latency_ms=latency))
            c.status, c.next_action = "needs_review", "Submission failed: retry or check the payer"
            summary = {"error": error, "agent_run_id": run.id}
            s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="submission.failed", detail=summary))
            s.commit()
            return summary

        code, display, reason, ref = answer["code"], answer["display"], answer["reason"], answer["preAuthRef"]
        sub.status, sub.external_id, sub.receipt_ref = "accepted", ref, answer["receipt"]
        s.add(PayerResponse(submission_id=sub.id, status=display, review_action_code=code, reason=reason,
                            raw_ref=answer["receipt"]))
        s.add(ToolCall(agent_run_id=run.id, tool=tool, input={"url": url, "idempotency_key": sub.idempotency_key},
                       output={"review_action": code, "display": display, "reason": reason,
                               "preAuthRef": ref}, latency_ms=latency))
        if kind == "request":
            c.stage, c.status, c.next_action = RESULT.get(code, RESULT["A4"])
        else:  # after a reply or an appeal the payer's answer is final in this demo
            c.stage, c.status, c.next_action = RESULT["A1"] if code == "A1" else ("closed", "denied", None)
            c.request = {**c.request, "followup": {**c.request["followup"], "sent": True}}
            flag_modified(c, "request")
        summary = {"channel": channel, "kind": kind, "review_action": code, "display": display, "reason": reason,
                   "preAuthRef": ref, "agent_run_id": run.id}
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="submission.sent",
                         detail={"channel": channel, "kind": kind, "idempotency_key": sub.idempotency_key, "url": url}))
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
    t0 = time.monotonic()
    if claim["channel"] == "portal":
        url, answer, error = await _via_portal(case_id, claim)
    else:
        url, answer, error = await _via_pas(claim)
    latency = int((time.monotonic() - t0) * 1000)
    return await asyncio.to_thread(_finish, case_id, claim["submission_id"], url, answer, error, latency, started,
                                   claim["kind"], claim["channel"])


async def _via_pas(claim: dict) -> tuple[str, dict | None, str | None]:
    url = f"{get_settings().pas_base_url}/{quote((payer_key(claim['payer']) or 'unknown').lower().replace(' ', '-'))}/Claim/{claim['op']}"
    try:
        async with httpx.AsyncClient(timeout=30) as http:
            r = await http.post(url, json=claim["payload"], headers={"Content-Type": "application/fhir+json"})
            r.raise_for_status()
            resp = r.json()
    except Exception as e:  # noqa: BLE001
        return url, None, str(e)[:200]
    code, display, reason = review_action(resp)
    return url, {"code": code, "display": display, "reason": reason, "preAuthRef": resp.get("preAuthRef"),
                 "receipt": f"ClaimResponse/{resp.get('id')}"}, None


def _new_browser_session(case_id: str, portal: str) -> int:
    with SessionLocal() as s:
        bs = BrowserSession(case_id=case_id, portal=portal, status="running", steps=[])
        s.add(bs)
        s.commit()
        return bs.id


def _end_browser_session(case_id: str, bs_id: int, status: str, steps: list[dict], result: dict | None,
                         error: str | None) -> None:
    with SessionLocal() as s:
        bs = s.get(BrowserSession, bs_id)
        bs.status, bs.steps = status, steps
        flag_modified(bs, "steps")
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="browser.session",
                         detail={"browser_session_id": bs_id, "portal": bs.portal, "status": status,
                                 "steps": len(steps), "result": result, "error": error},
                         screenshot_ref=steps[-1]["screenshot"] if steps else None))
        s.commit()


async def _via_portal(case_id: str, claim: dict) -> tuple[str, dict | None, str | None]:
    portal = PORTAL_PAYERS[payer_key(claim["payer"])]
    bs_id = await asyncio.to_thread(_new_browser_session, case_id, portal)
    folder = get_settings().screenshots_dir / str(bs_id)
    steps: list[dict] = []
    url = f"{get_settings().portal_base_url}/{portal}"

    def watch(event: str, data: dict) -> None:
        live.publish(case_id, event, data)

    watch("browser_started", {"session_id": bs_id, "portal": portal, "url": f"{url}/login"})
    try:
        form = portal_form(claim["request"], claim["coverage"])
        # 90s cap: a container that can't start Chromium otherwise hangs here forever instead of
        # erroring, leaving the case stuck and leaking a zombie browser process on the next try.
        result, steps = await asyncio.wait_for(
            submit_on_portal(form, folder, f"/api/screenshots/{bs_id}", on_step=steps.append, live=watch),
            timeout=90,
        )
    except Exception as e:  # noqa: BLE001
        await asyncio.to_thread(_end_browser_session, case_id, bs_id, "error", steps, None, str(e)[:200])
        watch("browser_finished", {"status": "error", "error": str(e)[:200]})
        return url, None, f"portal: {str(e)[:180]}"
    await asyncio.to_thread(_end_browser_session, case_id, bs_id, "done", steps, result, None)
    watch("browser_finished", {"status": "done", "result": {"ref": result["ref"], "display": result["display"]}})
    return result["url"], {"code": result["code"], "display": result["display"], "reason": result["reason"],
                           "preAuthRef": result["ref"], "receipt": f"portal:{result['ref']}"}, None
