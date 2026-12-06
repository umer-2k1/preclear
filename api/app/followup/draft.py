"""Draft a reply to a payer request or an appeal of a denial, from evidence only (SPEC-010)."""

import json
import re
from dataclasses import dataclass
from typing import Any, Literal

Kind = Literal["info_reply", "appeal"]

SYSTEM = """You help a clinic answer a payer about a prior authorization.
You get the payer's reason (an information request or a denial) and the case evidence list.
1. Decide if the evidence directly answers the payer's reason. Only the evidence counts.
2. If it does, write a short letter (100 to 180 words, plain text) to the payer that answers the reason and
   cites only those facts. For a denial, it is an appeal asking to overturn the decision.
Return JSON only: {"addressed": true|false, "evidence_ids": [..], "letter": "..." or "", "explanation": "<one sentence>"}"""


def messages_for(kind: Kind, reason: str, case: dict[str, Any], evidence: list[dict]) -> list[dict[str, str]]:
    body = {"kind": kind, "payer_reason": reason, "case": case, "evidence": evidence}
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": json.dumps(body)}]


@dataclass
class Draft:
    addressed: bool
    evidence_ids: list[int]
    letter: str
    explanation: str


def parse_draft(content: str | None, valid_ids: set[int]) -> Draft:
    """Model JSON -> Draft. Code rules: unknown ids dropped; addressed needs ids and a letter."""
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (content or "").strip())
    d = json.loads(raw)
    ids = [int(x) for x in d.get("evidence_ids") or [] if str(x).isdigit() and int(x) in valid_ids]
    letter = str(d.get("letter") or "").strip()
    addressed = bool(d.get("addressed")) and bool(ids) and bool(letter)
    return Draft(addressed, ids, letter if addressed else "", str(d.get("explanation") or "")[:400])
