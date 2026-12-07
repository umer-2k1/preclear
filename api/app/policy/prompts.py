"""Prompt for matching policy criteria to evidence (SPEC-007)."""

import json

from app.policy.policies import Policy

SYSTEM = """You check a prior authorization request against a payer medical policy.
For each criterion, decide from the evidence list only:
- "met": the evidence clearly shows the criterion. Cite the evidence ids that show it.
- "not_met": the evidence shows the criterion is not satisfied (for example 4 weeks when 6 are required).
- "unknown": the evidence does not mention it.
Never use outside knowledge or assume a missing record exists.
Return JSON only:
{"criteria": [{"id": "<criterion id>", "result": "met|not_met|unknown", "evidence_ids": [1, 2], "rationale": "<one sentence>"}]}
Write each rationale in plain English for a reader with no medical training: short words, no abbreviations, and explain any medical term you must use."""


def messages_for(policy: Policy, service: str, evidence: list[dict]) -> list[dict[str, str]]:
    body = {
        "policy": {"id": policy.id, "title": policy.title,
                   "criteria": [{"id": c.id, "text": c.text} for c in policy.criteria]},
        "requested_service": service,
        "evidence": evidence,
    }
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": json.dumps(body)}]
