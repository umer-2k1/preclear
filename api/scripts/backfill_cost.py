"""Fill agent_runs.cost from tokens for rows saved before D-024. Safe to run again."""

from decimal import Decimal

from sqlalchemy import select

from app.db import SessionLocal
from app.db.models import AgentRun
from app.llm import estimate_cost


def main() -> None:
    with SessionLocal() as s:
        rows = s.scalars(select(AgentRun).where(AgentRun.cost == 0, AgentRun.tokens_out > 0)).all()
        for r in rows:
            r.cost = Decimal(str(estimate_cost(r.model, r.tokens_in, r.tokens_out)))
        s.commit()
        print(f"updated {len(rows)} agent runs")


if __name__ == "__main__":
    main()
