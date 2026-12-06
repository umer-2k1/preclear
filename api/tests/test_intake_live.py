"""SPEC-003 live checks: real Epic sandbox, seeded HAPI, Neon. Run with: pytest -m live"""

import pytest
from sqlalchemy import select

from app.db import SessionLocal
from app.db.models import AuditEvent, Case
from app.fhir.sources import EpicSource, HapiSource
from app.intake.service import scan

pytestmark = pytest.mark.live


async def _scan(src):
    try:
        return await scan(src)
    finally:
        await src.aclose()


async def test_second_epic_scan_creates_nothing():
    await _scan(EpicSource())
    second = await _scan(EpicSource())
    assert second, "Epic returned no orders"
    assert not [r for r in second if r.outcome == "created"]
    assert not [r for r in second if r.outcome == "error"]


async def test_hapi_demo_orders_become_cases_with_audit():
    results = await _scan(HapiSource())
    ids = [r.case_id for r in results if r.outcome in ("created", "duplicate")]
    assert len(ids) >= 6, "run: python -m scripts.seed_hapi"
    with SessionLocal() as s:
        cases = s.scalars(select(Case).where(Case.id.in_(ids))).all()
        assert all(c.payer for c in cases), "seeded orders all have coverage"
        assert {"72148", "73721", "62323"} <= {c.service_code for c in cases}
        audited = set(s.scalars(select(AuditEvent.case_id).where(
            AuditEvent.case_id.in_(ids), AuditEvent.action == "intake.case_created")))
        assert audited == set(ids)
