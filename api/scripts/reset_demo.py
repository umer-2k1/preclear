"""Delete all cases and their records, and restart case numbers at AUTH-1001.

Dry run by default. Run with --yes to delete. Use before recording the demo, then
"Import orders" re-creates the cases from Epic and HAPI.
"""

import sys

from sqlalchemy import func, select, text

from app.db import SessionLocal
from app.db.models import Case

# Children first. audit_events has no cascade (append-only in the app); only this script clears it.
TABLES = ("case_documents", "tool_calls", "agent_runs", "browser_sessions", "payer_responses", "submissions",
          "reviews", "tasks", "requirements", "evidence_items", "audit_events", "cases")


def main() -> int:
    with SessionLocal() as s:
        n = s.scalar(select(func.count()).select_from(Case))
        print(f"{n} cases and all their records would be deleted; case numbers restart at AUTH-1001.")
        if "--yes" not in sys.argv:
            print("Dry run. Add --yes to delete.")
            return 0
        for t in TABLES:
            s.execute(text(f"DELETE FROM {t}"))
        s.execute(text("ALTER SEQUENCE case_number_seq RESTART WITH 1001"))
        s.commit()
        print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
