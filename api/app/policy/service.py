"""Policy agent: load the payer policy, match criteria to evidence, save results (SPEC-007)."""

import asyncio
import json
import re
import time
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select

from app.db import SessionLocal
from app.db.models import AgentRun, AuditEvent, Case, EvidenceItem, Requirement, Review, Task, ToolCall
from app.llm import complete
from app.policy.match import CriterionResult, guard, outcome
from app.policy.policies import Policy, policy_for
from app.policy.prompts import messages_for

ACTOR = "policy_agent"


def _load(case_id: str) -> dict | None:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "policy_match" or c.status != "agent_working":
            return None
        ev = s.scalars(select(EvidenceItem).where(EvidenceItem.case_id == case_id).order_by(EvidenceItem.id)).all()
        return {
            "payer": c.payer, "cpt": c.service_code, "service": c.service_display or c.service_code,
            "evidence": [{"id": e.id, "label": e.label, "value": e.value, "quote": e.quote} for e in ev],
        }


def _parse(content: str | None) -> list[dict]:
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (content or "").strip())
    data = json.loads(raw)
    items = data.get("criteria") if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ValueError("no criteria list in LLM output")
    return items


async def _match(case_id: str, policy: Policy, data: dict) -> tuple[list[CriterionResult], dict]:
    call = {"model": None, "tokens_in": 0, "tokens_out": 0, "error": None, "reasoning": None}
    t0 = time.monotonic()
    items: list[dict] = []
    try:
        resp = await complete("reasoning", messages_for(policy, data["service"], data["evidence"]),
                              session=f"preclear-{case_id}-policy", temperature=0,
                              response_format={"type": "json_object"})
        msg = resp.choices[0].message
        usage = getattr(resp, "usage", None)
        call.update(model=getattr(resp, "model", None),
                    tokens_in=getattr(usage, "prompt_tokens", 0) or 0,
                    tokens_out=getattr(usage, "completion_tokens", 0) or 0,
                    reasoning=(getattr(msg, "reasoning_content", None) or "")[:3000] or None)
        items = _parse(msg.content)
    except Exception as e:  # noqa: BLE001 - failure means every criterion is unknown
        call["error"] = str(e)[:200]
    call["latency_ms"] = int((time.monotonic() - t0) * 1000)
    return guard(policy, items, {e["id"] for e in data["evidence"]}), call


def _save(case_id: str, policy: Policy | None, results: list[CriterionResult], call: dict | None, started: datetime) -> dict:
    with SessionLocal() as s:
        c = s.get(Case, case_id)
        if c is None or c.stage != "policy_match" or c.status != "agent_working":
            return {}
        if policy is None:
            c.stage, c.status, c.next_action = "human_review", "needs_review", "No policy on file: review manually"
            s.add(Review(case_id=case_id, gate="conflict", comment=f"No demo policy for {c.payer} CPT {c.service_code}"))
            summary = {"policy_id": None, "reason": "No policy on file"}
            s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="policy.matched", detail=summary))
            s.commit()
            return summary

        run = AgentRun(case_id=case_id, node="policy_match", model_role="reasoning", model=call["model"],
                       tokens_in=call["tokens_in"], tokens_out=call["tokens_out"], cost=Decimal(0),
                       started_at=started, ended_at=datetime.now(UTC), latency_ms=call["latency_ms"])
        s.add(run)
        s.flush()
        counts = {r: sum(x.result == r for x in results) for r in ("met", "not_met", "unknown")}
        s.add(ToolCall(agent_run_id=run.id, tool="policy.load", input={"payer": c.payer, "cpt": c.service_code},
                       output={"policy_id": policy.id, "title": policy.title, "criteria": len(policy.criteria)}))
        s.add(ToolCall(agent_run_id=run.id, tool="llm.match", input={"policy_id": policy.id, "criteria": len(policy.criteria)},
                       output={**counts, "model": call["model"], "reasoning": call["reasoning"]},
                       status="error" if call["error"] else "ok", latency_ms=call["latency_ms"]))
        s.add_all(Requirement(case_id=case_id, policy_id=policy.id, criterion_id=r.criterion_id, text=r.text,
                              result=r.result, evidence_ids=r.evidence_ids, rationale=r.rationale) for r in results)
        if outcome(results) == "all_met":
            c.stage, c.status, c.next_action = "prepare", "agent_working", "Prepare request"
        else:
            c.status, c.next_action = "missing_records", "Close documentation gaps"
            s.add_all(Task(case_id=case_id, kind="documentation_gap", title=f"Find documentation: {r.text}", owner="clinic")
                      for r in results if r.result != "met")
        summary = {"policy_id": policy.id, "policy_title": policy.title, **counts, "error": call["error"],
                   "agent_run_id": run.id,
                   # what this run decided, so each card shows its own comparison (SPEC-014)
                   "results": [{"text": r.text, "result": r.result, "evidence_ids": r.evidence_ids,
                                "rationale": r.rationale} for r in results]}
        s.add(AuditEvent(case_id=case_id, actor=ACTOR, action="policy.matched", detail=summary))
        s.commit()
        return summary


async def run_case(case_id: str) -> dict | None:
    data = await asyncio.to_thread(_load, case_id)
    if data is None:
        return None
    started = datetime.now(UTC)
    policy = policy_for(data["payer"], data["cpt"])
    results, call = (await _match(case_id, policy, data)) if policy else ([], None)
    return await asyncio.to_thread(_save, case_id, policy, results, call, started)


def waiting_case_ids() -> list[str]:
    with SessionLocal() as s:
        return list(s.scalars(select(Case.id).where(Case.stage == "policy_match", Case.status == "agent_working")))


async def run_all() -> dict[str, dict | None]:
    ids = await asyncio.to_thread(waiting_case_ids)
    results = await asyncio.gather(*(run_case(i) for i in ids), return_exceptions=True)
    return {i: (r if not isinstance(r, Exception) else {"error": str(r)[:200]}) for i, r in zip(ids, results, strict=True)}
