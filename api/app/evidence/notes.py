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
