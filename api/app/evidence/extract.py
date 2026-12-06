"""LLM extraction of note facts, then the quote check (SPEC-005)."""

import json
import re
from dataclasses import dataclass, field
from typing import Any

from app.evidence.facts import Fact
from app.evidence.notes import Note, quote_found
from app.evidence.prompts import LABELS

NOTE_CONFIDENCE = 0.9


def parse_facts(content: str | None) -> list[dict[str, Any]]:
    """LLM text -> list of fact dicts. Strips code fences. Bad JSON -> ValueError."""
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (content or "").strip())
    data = json.loads(raw)
    facts = data.get("facts") if isinstance(data, dict) else data
    if not isinstance(facts, list):
        raise ValueError("no facts list in LLM output")
    return [f for f in facts if isinstance(f, dict)]


@dataclass
class NoteResult:
    facts: list[Fact] = field(default_factory=list)
    dropped: int = 0


def grounded_facts(note: Note, items: list[dict[str, Any]]) -> NoteResult:
    """Keep facts with a known label and a quote that is really in the note."""
    out = NoteResult()
    for it in items:
        label, value, quote = it.get("label"), it.get("value"), it.get("quote")
        if label not in LABELS or not value or not quote_found(quote, note.text):
            out.dropped += 1
            continue
        out.facts.append(Fact(label, str(value)[:300], "document", note.ref, str(quote), NOTE_CONFIDENCE))
    return out
