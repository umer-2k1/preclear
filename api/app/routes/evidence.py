from fastapi import APIRouter, HTTPException

from app.evidence.service import run_all, run_case

router = APIRouter(prefix="/api", tags=["evidence"])


@router.post("/cases/{case_id}/evidence")
async def collect_case(case_id: str) -> dict:
    summary = await run_case(case_id)
    if summary is None:
        raise HTTPException(409, f"case {case_id} is not waiting for evidence")
    return summary


@router.post("/evidence/run")
async def collect_all() -> dict[str, dict | None]:
    """Run the Evidence agent on every case in stage=evidence, status=agent_working."""
    return await run_all()
