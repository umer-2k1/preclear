from fastapi import APIRouter

from app.policy.service import run_all

router = APIRouter(prefix="/api", tags=["policy"])


@router.post("/policy/run")
async def match_all() -> dict[str, dict | None]:
    """Run the Policy agent on every case in stage=policy_match, status=agent_working."""
    return await run_all()
