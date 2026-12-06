"""Match policy criteria to evidence: LLM answer plus code guards (SPEC-007, D-020)."""

from dataclasses import dataclass
from typing import Any, Literal

from app.policy.policies import Policy

Result = Literal["met", "not_met", "unknown"]


@dataclass
class CriterionResult:
    criterion_id: str
    text: str
    result: Result
    evidence_ids: list[int]
    rationale: str


def guard(policy: Policy, items: list[dict[str, Any]], valid_ids: set[int]) -> list[CriterionResult]:
    """Model output -> one result per criterion, in policy order. The code has the last word."""
    by_id = {str(i.get("id")): i for i in items if isinstance(i, dict)}
    out = []
    for c in policy.criteria:
        it = by_id.get(c.id)
        if it is None:
            out.append(CriterionResult(c.id, c.text, "unknown", [], "Not assessed by the model."))
            continue
        result = it.get("result") if it.get("result") in ("met", "not_met", "unknown") else "unknown"
        ids = [int(x) for x in it.get("evidence_ids") or [] if str(x).isdigit() and int(x) in valid_ids]
        rationale = str(it.get("rationale") or "").strip()[:500]
        if result == "met" and not ids:
            result, rationale = "unknown", f"No source cited. {rationale}".strip()
        out.append(CriterionResult(c.id, c.text, result, ids, rationale))
    return out


def outcome(results: list[CriterionResult]) -> Literal["all_met", "gaps"]:
    return "all_met" if results and all(r.result == "met" for r in results) else "gaps"
