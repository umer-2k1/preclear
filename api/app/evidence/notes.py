"""Clinical notes from DocumentReference, and the quote check (SPEC-005). Pure functions."""

import base64
import re
from dataclasses import dataclass
from typing import Any


@dataclass
class Note:
    ref: str
    title: str
    date: str | None
    text: str


def read_notes(source: str, docs: list[dict[str, Any]]) -> list[Note]:
    """Plain-text attachments only. Scanned PDFs need the vision role (later)."""
    out = []
    for d in docs:
        for c in d.get("content") or []:
            a = c.get("attachment") or {}
            if not a.get("data") or not (a.get("contentType") or "").startswith("text/plain"):
                continue
            text = base64.b64decode(a["data"]).decode("utf-8", errors="replace").strip()
            title = (d.get("type") or {}).get("text") or a.get("title") or "Clinical note"
            out.append(Note(f"{source}:DocumentReference/{d['id']}", title, d.get("date"), text))
    return sorted(out, key=lambda n: n.date or "")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def quote_found(quote: str | None, text: str) -> bool:
    """A fact from a note is kept only if its quote is really in the note."""
    q = _norm(quote or "")
    return len(q) >= 4 and q in _norm(text)
