import asyncio
import time
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import APIRouter
from sqlalchemy import text

from app import __version__, llm
from app.db import engine
from app.integrations.epic import EpicClient
from app.integrations.stedi import StediClient

router = APIRouter(prefix="/api/health", tags=["health"])

# Epic sandbox test patient (Camila Lopez). Proves token + FHIR read work.
EPIC_PROBE_PATIENT = "Patient/erXuFYUfucBZaryVksYEcMg3"


@router.get("")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


async def _epic() -> str:
    c = EpicClient()
    try:
        p = await c.get(EPIC_PROBE_PATIENT)
        return f"sandbox · read {p['resourceType']}"
    finally:
        await c.aclose()


async def _stedi() -> str:
    c = StediClient()
    try:
        if not await c.auth_ok():
            raise RuntimeError("key rejected")
        return "test mode · key accepted"
    finally:
        await c.aclose()


async def _llm() -> str:
    return f"{len(await llm.list_models())} models"


async def _db() -> str:
    def q() -> str:
        with engine.connect() as conn:
            return conn.execute(text("show server_version")).scalar_one()

    return f"postgres {await asyncio.to_thread(q)}"


async def _check(name: str, fn: Callable[[], Awaitable[str]]) -> dict[str, Any]:
    t = time.perf_counter()
    try:
        detail = await asyncio.wait_for(fn(), timeout=20)
        status = "ok"
    except Exception as e:  # noqa: BLE001 - report, never raise
        # Error text only; never echo config values.
        detail, status = type(e).__name__ + ": " + str(e)[:160], "error"
    return {"name": name, "status": status, "detail": detail, "latency_ms": round((time.perf_counter() - t) * 1000)}


@router.get("/integrations")
async def integrations() -> dict[str, Any]:
    checks = await asyncio.gather(
        _check("epic", _epic), _check("stedi", _stedi), _check("llm", _llm), _check("database", _db)
    )
    return {"status": "ok" if all(c["status"] == "ok" for c in checks) else "degraded", "integrations": checks}
