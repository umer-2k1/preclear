"""SPEC-002 checks against the real Neon database. Run with: pytest -m live"""

import uuid

import pytest
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from app.db import SessionLocal
from app.db.models import AuditEvent, Case, EvidenceItem

pytestmark = pytest.mark.live


@pytest.fixture
def order_ref():
    ref = f"test/ServiceRequest/{uuid.uuid4()}"
    yield ref
    with SessionLocal() as s:
        ids = s.scalars(select(Case.id).where(Case.source_order_ref == ref)).all()
        for cid in ids:
            s.execute(delete(AuditEvent).where(AuditEvent.case_id == cid))
            s.execute(delete(Case).where(Case.id == cid))
        s.commit()


def new_case(ref: str) -> Case:
    return Case(source_order_ref=ref, patient_ref="Patient/x", service_code="72148", diagnosis_codes=["M54.16"])


def test_case_gets_readable_id_and_evidence_round_trips(order_ref):
    with SessionLocal() as s:
        c = new_case(order_ref)
        s.add(c)
        s.flush()
        assert c.id.startswith("AUTH-")
        s.add(EvidenceItem(case_id=c.id, label="Neuro exam", value="Positive SLR", source_type="fhir",
                           source_ref="DocumentReference/eNote4502"))
        s.add(AuditEvent(case_id=c.id, actor="intake", action="case.created"))
        s.commit()
        cid = c.id

    with SessionLocal() as s:
        c = s.get(Case, cid)
        assert [e.source_ref for e in c.evidence] == ["DocumentReference/eNote4502"]
        assert s.scalar(select(AuditEvent.action).where(AuditEvent.case_id == cid)) == "case.created"


def test_same_order_cannot_make_two_cases(order_ref):
    with SessionLocal() as s:
        s.add(new_case(order_ref))
        s.commit()
    with SessionLocal() as s:
        s.add(new_case(order_ref))
        with pytest.raises(IntegrityError):
            s.commit()


def test_bad_status_is_rejected(order_ref):
    with SessionLocal() as s:
        c = new_case(order_ref)
        c.status = "maybe"
        s.add(c)
        with pytest.raises(IntegrityError):
            s.commit()
