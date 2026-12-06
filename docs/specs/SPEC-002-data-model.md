# SPEC-002 · Data model and migrations

- **Status:** done
- **Milestone:** M1
- **Related decisions:** D-007, D-008

## Goal
Postgres tables on Neon for cases, evidence, reviews, submissions and the audit log, managed by migrations.

## Scope
In: SQLAlchemy 2 models, Alembic migrations, a session helper, a seed command for demo cases.
Out: LangGraph checkpoint tables (created by the official checkpointer in SPEC-006).

## Behavior
- Tables as listed in `docs/data-model.md`.
- `cases.id` is a readable ID (`AUTH-1001`), generated from a sequence.
- `cases.source_order_ref` is unique: one order makes one case (duplicate protection).
- `audit_events` is append-only: the app never updates or deletes rows.
- Enum-like fields use text with check constraints, so new values need a migration.
- `alembic upgrade head` creates everything on an empty database.

## Acceptance criteria
- [x] `alembic upgrade head` succeeds on Neon.
- [x] Inserting two cases with the same `source_order_ref` fails.
- [x] Test creates a case, adds evidence and an audit event, and reads them back.
- [x] `alembic downgrade base` then `upgrade head` works.

## Verification
- 2026-12-06: `alembic upgrade head`, `downgrade base`, `upgrade head` all succeeded on Neon.
- `tests/test_db_live.py` (3 tests): readable `AUTH-` IDs from a sequence starting at 1001, duplicate `source_order_ref` rejected, invalid status rejected by CHECK constraint.
- Migration: `api/migrations/versions/984ed48b2886_initial_schema.py`.
