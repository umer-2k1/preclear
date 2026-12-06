from dataclasses import asdict

from fastapi import APIRouter

from app.fhir.sources import get_source
from app.intake.service import scan
from app.schemas import ScanOut, ScanRequest

router = APIRouter(prefix="/api/intake", tags=["intake"])


@router.post("/scan", response_model=ScanOut)
async def scan_source(body: ScanRequest) -> ScanOut:
    source = get_source(body.source)
    try:
        results = await scan(source)
    finally:
        await source.aclose()
    count = lambda k: sum(1 for r in results if r.outcome == k)  # noqa: E731
    return ScanOut(
        source=body.source,
        created=count("created"),
        duplicate=count("duplicate"),
        skipped=count("skipped"),
        error=count("error"),
        results=[asdict(r) for r in results],
    )
