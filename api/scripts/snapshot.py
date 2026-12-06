"""Record and replay the demo data (SPEC-012).

    python -m scripts.snapshot save [name]          # database + screenshots -> api/demo/<name>/
    python -m scripts.snapshot load [name] --yes    # replaces ALL demo data with the snapshot
    python -m scripts.snapshot rewind <from> <to> <case_id>   # copy, with the case back at its submit gate

A loaded snapshot needs no Epic, Stedi or LLM calls: every case, agent run, tool call,
human decision and browser screenshot comes back exactly as recorded.
"""

import json
import shutil
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from sqlalchemy import DateTime, Numeric, func, select, text

from app.config import get_settings
from app.db import SessionLocal
from app.db.models import Base
from scripts.reset_demo import TABLES

DEMO_DIR = Path(__file__).resolve().parents[1] / "demo"
PARENTS_FIRST = tuple(reversed(TABLES))


def _encode(v: Any) -> Any:
    if isinstance(v, datetime):
        return v.isoformat()
    if isinstance(v, Decimal):
        return str(v)
    return v


def _decode(table: str, row: dict[str, Any]) -> dict[str, Any]:
    cols = Base.metadata.tables[table].columns
    out = {}
    for k, v in row.items():
        if v is not None and isinstance(cols[k].type, DateTime):
            v = datetime.fromisoformat(v)
        elif v is not None and isinstance(cols[k].type, Numeric):
            v = Decimal(v)
        out[k] = v
    return out


def save(name: str) -> None:
    folder = DEMO_DIR / name
    data: dict[str, list[dict]] = {}
    with SessionLocal() as s:
        for t in PARENTS_FIRST:
            table = Base.metadata.tables[t]
            rows = s.execute(select(table).order_by(*table.primary_key.columns)).mappings()
            data[t] = [{k: _encode(v) for k, v in r.items()} for r in rows]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "data.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    shots = get_settings().screenshots_dir
    if shots.is_dir():
        shutil.copytree(shots, folder / "screenshots", dirs_exist_ok=True)
    print(f"saved {sum(map(len, data.values()))} rows from {len(data)} tables to {folder}")


def load(name: str, yes: bool) -> None:
    folder = DEMO_DIR / name
    data = json.loads((folder / "data.json").read_text())
    print(f"would replace all demo data with {folder} ({len(data['cases'])} cases)")
    if not yes:
        print("Dry run. Add --yes to load.")
        return
    with SessionLocal() as s:
        for t in TABLES:
            s.execute(text(f"DELETE FROM {t}"))
        for t in PARENTS_FIRST:
            if data.get(t):
                s.execute(Base.metadata.tables[t].insert(), [_decode(t, r) for r in data[t]])
            # Identity columns: the next new row must not reuse a loaded id.
            if "id" in Base.metadata.tables[t].columns and t != "cases":
                top = s.scalar(select(func.max(Base.metadata.tables[t].c.id))) or 0
                s.execute(text(f"ALTER TABLE {t} ALTER COLUMN id RESTART WITH {top + 1}"))
        top_case = s.scalar(text("SELECT max(substring(id from 6)::int) FROM cases")) or 1000
        s.execute(text(f"ALTER SEQUENCE case_number_seq RESTART WITH {top_case + 1}"))
        s.commit()
    if (folder / "screenshots").is_dir():
        shutil.copytree(folder / "screenshots", get_settings().screenshots_dir, dirs_exist_ok=True)
    print("loaded")


def rewind_to_gate(data: dict[str, list[dict]], case_id: str) -> dict[str, list[dict]]:
    """Put one case back where a person must approve its submission. Pure: returns new data.

    Everything the case recorded after the submit gate opened is dropped (approval, submission,
    browser session, payer answer, submit agent run). Other cases are not changed.
    """
    gate = max((r for r in data["reviews"] if r["case_id"] == case_id and r["gate"] == "submit"),
               key=lambda r: r["created_at"], default=None)
    if gate is None:
        raise ValueError(f"{case_id} has no submit gate in this snapshot")
    t0 = gate["created_at"]  # ISO strings with the same offset sort in time order

    def later(r: dict, col: str) -> bool:
        return r.get("case_id") == case_id and r[col] > t0

    out = {t: list(rows) for t, rows in data.items()}
    gone_subs = {r["id"] for r in out["submissions"] if later(r, "created_at")}
    gone_runs = {r["id"] for r in out["agent_runs"] if later(r, "started_at")}
    out["submissions"] = [r for r in out["submissions"] if r["id"] not in gone_subs]
    out["payer_responses"] = [r for r in out["payer_responses"] if r["submission_id"] not in gone_subs]
    out["agent_runs"] = [r for r in out["agent_runs"] if r["id"] not in gone_runs]
    out["tool_calls"] = [r for r in out["tool_calls"] if r["agent_run_id"] not in gone_runs]
    for t in ("browser_sessions", "audit_events", "case_documents", "tasks"):
        out[t] = [r for r in out[t] if not later(r, "created_at")]
    out["reviews"] = [{**r, "decision": "pending", "reviewer": None, "comment": None, "decided_at": None}
                      if r["id"] == gate["id"] else r for r in out["reviews"] if not later(r, "created_at")]
    out["cases"] = [{**c, "stage": "human_review", "status": "needs_review", "next_action": "Approve submission",
                     "updated_at": t0} if c["id"] == case_id else c for c in out["cases"]]
    return out


def rewind(src: str, dst: str, case_id: str) -> None:
    data = rewind_to_gate(json.loads((DEMO_DIR / src / "data.json").read_text()), case_id)
    folder = DEMO_DIR / dst
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "data.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    print(f"saved {dst}: {case_id} waits at the submit gate")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args[:1] == ["rewind"] and len(args) == 4:
        rewind(*args[1:])
        return 0
    if not args or args[0] not in ("save", "load"):
        print(__doc__)
        return 2
    name = args[1] if len(args) > 1 else "default"
    save(name) if args[0] == "save" else load(name, "--yes" in sys.argv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
