# SPEC-002 · Data model and migrations

- **Status:** in progress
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
- [ ] `alembic upgrade head` succeeds on Neon.
- [ ] Inserting two cases with the same `source_order_ref` fails.
- [ ] Test creates a case, adds evidence and an audit event, and reads them back.
- [ ] `alembic downgrade base` then `upgrade head` works.

## Verification
To be filled when done.
