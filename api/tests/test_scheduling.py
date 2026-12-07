from datetime import date

from app.fhir.ehr import appointment_resource
from app.scheduling.service import first_slot
from app.workflow.thread import build_thread


def test_first_slot_is_a_weekday_three_days_ahead():
    start, end = first_slot(date(2026, 12, 7))  # Monday
    assert start.date() == date(2026, 12, 10) and start.hour == 9
    assert (end - start).seconds == 45 * 60


def test_first_slot_skips_the_weekend():
    start, _ = first_slot(date(2026, 12, 10))  # Thursday + 3 = Sunday
    assert start.date() == date(2026, 12, 14)  # Monday


def test_appointment_resource_links_order_patient_and_auth():
    r = appointment_resource(case_id="AUTH-1003", patient_id="p1", order_id="o9", service="MRI",
                             start="2026-12-10T09:00:00-06:00", end="2026-12-10T09:45:00-06:00", auth_ref="NWH-1")
    assert r["status"] == "booked"
    assert r["basedOn"] == [{"reference": "ServiceRequest/o9"}]
    assert r["participant"][0]["actor"] == {"reference": "Patient/p1"}
    assert r["identifier"][0]["value"] == "AUTH-1003-appt"
    assert "NWH-1" in r["comment"]


def test_thread_shows_the_booking():
    ev = {"id": 1, "actor": "scheduling_agent", "action": "appointment.booked", "created_at": "2026-12-07T10:00:00Z",
          "detail": {"status": "booked", "service": "MRI lumbar spine", "start": "2026-12-10T09:00:00-06:00",
                     "ehr_ref": "hapi:Appointment/42", "auth": "NWH-1", "agent_run_id": None}}
    [msg] = build_thread({}, [ev], {}, {})
    assert msg["agent"] == "Scheduling agent"
    assert "Booked MRI lumbar spine on 2026-12-10 at 09:00 (Appointment/42)" in msg["parts"][-1]["text"]
