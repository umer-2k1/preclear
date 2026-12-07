"""LangGraph case workflow (SPEC-006). The graph routes; agents stay plain services."""

import asyncio
from typing import Any, TypedDict

from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph

from app.coverage import service as coverage
from app.db import SessionLocal
from app.db.models import Case
from app.evidence import service as evidence
from app.followup import service as followup
from app.policy import service as policy
from app.request import service as prepare
from app.request import submit
from app.scheduling import service as scheduling


class CaseState(TypedDict, total=False):
    case_id: str
    stage: str
    status: str
    steps: list[str]
    last: dict[str, Any] | None


AGENTS = {
    "coverage": coverage.run_case,
    "evidence": evidence.run_case,
    "policy_match": policy.run_case,
    "prepare": prepare.run_case,
    "submit": submit.run_case,  # only after a person approves (D-021)
    "follow_up": followup.run_case,
    "schedule": scheduling.run_case,  # after an approval (SPEC-013)
}


def route(stage: str | None, status: str | None) -> str:
    """Which agent runs next. Anything that is not an agent's job ends the run."""
    if stage == "follow_up" and status in ("agent_working", "payer_pended", "denied"):
        return "follow_up"  # a payer answer is the follow-up agent's job
    if status == "agent_working" and stage in AGENTS:
        return stage
    return END


def _read(case_id: str) -> tuple[str | None, str | None]:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        return (c.stage, c.status) if c else (None, None)


async def _refresh(state: CaseState) -> CaseState:
    stage, status = await asyncio.to_thread(_read, state["case_id"])
    return {"stage": stage, "status": status}


def _next(state: CaseState) -> str:
    return route(state.get("stage"), state.get("status"))


def _node(name: str):
    async def run(state: CaseState) -> CaseState:
        get_stream_writer()({"type": "node_started", "node": name})
        summary = await AGENTS[name](state["case_id"])
        return {**await _refresh(state), "steps": [*state.get("steps", []), name], "last": summary}
    return run


def build_graph():
    g = StateGraph(CaseState)
    g.add_node("load", _refresh)
    for name in AGENTS:
        g.add_node(name, _node(name))
    g.add_edge(START, "load")
    # Only the moves that can happen. prepare ends at the human approval gate; submit starts a new run.
    g.add_conditional_edges("load", _next, {n: n for n in AGENTS} | {END: END})
    g.add_conditional_edges("coverage", _next, {"evidence": "evidence", END: END})
    g.add_conditional_edges("evidence", _next, {"policy_match": "policy_match", END: END})
    g.add_conditional_edges("policy_match", _next, {"prepare": "prepare", END: END})
    g.add_conditional_edges("prepare", _next, {END: END})
    g.add_conditional_edges("submit", _next, {"follow_up": "follow_up", "schedule": "schedule", END: END})
    g.add_conditional_edges("schedule", _next, {END: END})
    g.add_conditional_edges("follow_up", _next, {END: END})
    return g.compile()


GRAPH = build_graph()
