from fastapi import APIRouter, HTTPException

from app.coverage.service import run_all, run_case

router = APIRouter(prefix="/api", tags=["coverage"])


@router.post("/cases/{case_id}/coverage")
async def check_case(case_id: str) -> dict:
    summary = await run_case(case_id)
    if summary is None:
        raise HTTPException(409, f"case {case_id} is not waiting for a coverage check")
    return summary


@router.post("/coverage/run")
async def check_all() -> dict[str, dict | None]:
    """Run the Coverage agent on every case in stage=coverage, status=agent_working."""
    return await run_all()
