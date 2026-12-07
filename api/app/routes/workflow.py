from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.db.models import AgentRun, AuditEvent, Case, ToolCall
from app.schemas import CaseOut
from app.workflow.graph import GRAPH
from app.workflow import live
from app.workflow.stream import RUNNING, sse, start_run
from app.workflow.thread import build_thread

router = APIRouter(prefix="/api", tags=["workflow"])


def _row(obj, cols: tuple[str, ...]) -> dict:
    return {c: getattr(obj, c) for c in cols}


@router.get("/cases/{case_id}/thread")
def case_thread(case_id: str, s: Session = Depends(get_session)) -> list[dict]:
    case = s.get(Case, case_id)
    if not case:
        raise HTTPException(404, f"case {case_id} not found")
    events = [_row(e, ("id", "actor", "action", "detail", "created_at"))
              for e in s.scalars(select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.id))]
    runs = {r.id: _row(r, ("id", "model", "tokens_in", "tokens_out", "latency_ms"))
            for r in s.scalars(select(AgentRun).where(AgentRun.case_id == case_id))}
    calls: dict[int, list[dict]] = {}
    if runs:
        for c in s.scalars(select(ToolCall).where(ToolCall.agent_run_id.in_(runs)).order_by(ToolCall.id)):
            calls.setdefault(c.agent_run_id, []).append(_row(c, ("id", "tool", "input", "output", "status", "latency_ms")))
    return build_thread(CaseOut.model_validate(case).model_dump(), events, runs, calls)


@router.post("/cases/{case_id}/run")
async def run_case(case_id: str, s: Session = Depends(get_session)) -> dict:
    """Start the LangGraph workflow on one case in the background. Watch it on /live."""
    if not s.get(Case, case_id):
        raise HTTPException(404, f"case {case_id} not found")
    if not start_run(case_id):
        return {"started": False, "message": "Agents are already working on this case."}
    return {"started": True}


@router.get("/cases/{case_id}/live")
async def case_live(case_id: str, request: Request) -> StreamingResponse:
    """Server-Sent Events for one case: runs and the browser agent, live (SPEC-015)."""
    async def stream():
        async for item in live.watch(case_id, running=case_id in RUNNING):
            if await request.is_disconnected():
                break
            yield ": ping\n\n" if item is None else sse(*item)
    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.get("/workflow/graph")
def workflow_graph() -> dict:
    """Nodes and edges of the compiled LangGraph graph."""
    g = GRAPH.get_graph()
    return {
        "nodes": list(g.nodes),
        "edges": [{"source": e.source, "target": e.target, "conditional": e.conditional} for e in g.edges],
        "mermaid": g.draw_mermaid(),
    }
