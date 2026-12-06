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


@dataclass
class LlmCall:
    model: str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: int = 0
    error: str | None = None
    reasoning: str | None = None  # the model's own reasoning text, when it returns one


async def extract_note(note: Note, session: str) -> tuple[NoteResult, LlmCall]:
    """One `extract` role call per note. Failure -> no facts, error recorded (never guessed)."""
    import time

    from app.evidence.prompts import messages_for
    from app.llm import complete

    call = LlmCall()
    t0 = time.monotonic()
    try:
        resp = await complete("extract", messages_for(note.title, note.text), session=session, temperature=0,
                              response_format={"type": "json_object"})
        call.model = getattr(resp, "model", None)
        usage = getattr(resp, "usage", None)
        call.tokens_in = getattr(usage, "prompt_tokens", 0) or 0
        call.tokens_out = getattr(usage, "completion_tokens", 0) or 0
        msg = resp.choices[0].message
        call.reasoning = (getattr(msg, "reasoning_content", None) or "")[:2000] or None
        result = grounded_facts(note, parse_facts(msg.content))
    except Exception as e:  # noqa: BLE001
        call.error = str(e)[:200]
        result = NoteResult()
    call.latency_ms = int((time.monotonic() - t0) * 1000)
    return result, call
