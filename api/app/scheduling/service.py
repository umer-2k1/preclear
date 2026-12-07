"""Scheduling agent: after an approval, book the procedure in the EHR (SPEC-013, D-026). No model needed."""

import asyncio
import time
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import httpx
from sqlalchemy import select
from sqlalchemy.orm.attributes import flag_modified

from app.db import SessionLocal
from app.db.models import AgentRun, AuditEvent, Case, Submission, ToolCall
from app.fhir.ehr import Ehr, appointment_resource

ACTOR = "scheduling_agent"
CLINIC_TZ = ZoneInfo("America/Chicago")
LEAD_DAYS = 3
MINUTES = 45


def first_slot(today: date) -> tuple[datetime, datetime]:
    """First weekday at 09:00 clinic time, at least LEAD_DAYS ahead (time for the patient to prepare)."""
    d = today + timedelta(days=LEAD_DAYS)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    start = datetime(d.year, d.month, d.day, 9, 0, tzinfo=CLINIC_TZ)
    return start, start + timedelta(minutes=MINUTES)


def _claim(case_id: str) -> dict | None:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "schedule":
            return None
        auth = s.scalar(select(Submission.external_id).where(
            Submission.case_id == case_id, Submission.status == "accepted").order_by(Submission.id.desc()))
        return {"patient_ref": c.patient_ref, "order_ref": c.source_order_ref,
                "service": c.service_display or c.service_code, "auth": auth}


def _finish(case_id: str, appt: dict, call: dict, started: datetime, latency: int) -> dict:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        run = AgentRun(case_id=case_id, node="schedule", started_at=started, ended_at=datetime.now(UTC),
                       latency_ms=latency, cost=Decimal(0))
        s.add(run)
        s.flush()
        s.add(ToolCall(agent_run_id=run.id, latency_ms=latency, **call))
        c.request = {**(c.request or {}), "appointment": appt}
        flag_modified(c, "request")
        c.stage, c.status = "closed", "approved"
        c.next_action = None if appt["status"] == "booked" else "Book the slot in Epic"
        summary = {**appt, "agent_run_id": run.id}
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="appointment.booked", detail=summary))
        s.commit()
        return summary


async def run_case(case_id: str) -> dict | None:
    job = await asyncio.to_thread(_claim, case_id)
    if job is None:
        return None
    started, t0 = datetime.now(UTC), time.monotonic()
    start, end = first_slot(datetime.now(CLINIC_TZ).date())
    appt = {"start": start.isoformat(), "end": end.isoformat(), "service": job["service"], "auth": job["auth"]}

    source, _, patient = job["patient_ref"].partition(":")
    if source != "hapi":  # the Epic sandbox is read-only (D-016)
        appt |= {"status": "proposed", "ehr_ref": None, "note": "Epic sandbox is read-only; staff book this slot in Epic."}
        call = {"tool": "ehr.book_appointment", "input": {"ehr": source, **appt}, "output": {"skipped": appt["note"]}}
        return await asyncio.to_thread(_finish, case_id, appt, call, started, int((time.monotonic() - t0) * 1000))

    resource = appointment_resource(
        case_id=case_id, patient_id=patient.split("/")[-1], order_id=job["order_ref"].split("/")[-1],
        service=job["service"], start=appt["start"], end=appt["end"], auth_ref=job["auth"])
    ehr = Ehr()
    try:
        appt_id = await ehr.book(resource)
        appt |= {"status": "booked", "ehr_ref": f"hapi:Appointment/{appt_id}"}
        call = {"tool": "ehr.book_appointment", "input": {"ehr": "hapi", **{k: appt[k] for k in ("start", "end", "service")}},
                "output": {"appointment": appt["ehr_ref"], "status": "booked"}}
    except httpx.HTTPError as e:
        appt |= {"status": "proposed", "ehr_ref": None, "note": f"EHR write failed, book by hand: {str(e)[:150]}"}
        call = {"tool": "ehr.book_appointment", "input": {"ehr": "hapi", "start": appt["start"]},
                "output": {"error": str(e)[:200]}, "status": "error"}
    finally:
        await ehr.aclose()
    return await asyncio.to_thread(_finish, case_id, appt, call, started, int((time.monotonic() - t0) * 1000))
