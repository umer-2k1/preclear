import pytest
from sqlalchemy import select

from app.db import SessionLocal
from app.db.models import CaseDocument, EvidenceItem
from app.evidence.notes import quote_found, read_notes
from app.fhir.sources import get_source


@pytest.mark.live
async def test_every_saved_note_quote_is_in_its_note():
    with SessionLocal() as s:
        items = s.scalars(select(EvidenceItem).where(EvidenceItem.source_type == "document")).all()
        # Outside records added by staff (SPEC-010) live in our DB, not on the FHIR server.
        texts = {f"upload:CaseDocument/{d.id}": d.text for d in s.scalars(select(CaseDocument))}
    if not items:
        pytest.skip("no note evidence yet: run POST /api/evidence/run first")
    src = get_source("hapi")
    try:
        for ref in {i.source_ref for i in items} - texts.keys():
            doc = await src.get(ref.split(":", 1)[1])
            texts[ref] = read_notes("hapi", [doc])[0].text
    finally:
        await src.aclose()
    bad = [(i.id, i.quote) for i in items if not quote_found(i.quote, texts[i.source_ref])]
    assert bad == []
