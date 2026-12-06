# Status

**Last updated:** 2026-12-06 · **Commits:** ~65 of the 300 target

## Done
- M0: accounts (Epic, Stedi, OpenCode Go, Neon), all tested.
- M0.5: UI mockup (`design/ui-mockup.html`) and docs.
- SPEC-001 repo scaffold: FastAPI (`api/`), web shell (`apps/web/`), live Integrations page.
- SPEC-002 data model: 11 tables on Neon via Alembic, live tests pass.
- GitHub: private repo `umer-2k1/preclear`, pushed.

## How to run
```bash
# API (terminal 1), from repo root
pnpm dev:api            # uvicorn on :8000, uses api/.venv (Python 3.13)

# Web (terminal 2), Node 22 (see .nvmrc)
nvm use && pnpm install && pnpm dev:web   # Vite on :5173, proxies /api
```
Tests: `cd api && .venv/bin/pytest` (unit) and `.venv/bin/pytest -m live` (Neon, sandboxes).

## In progress
- Nothing.

## Next step
1. Write SPEC-003 (Epic intake: order to case) and build it: poll or import an Epic `ServiceRequest`, create one case, show cases in Dashboard and Cases pages.
2. SPEC-004 Stedi eligibility (use Stedi mock requests).

## Waiting on owner
- Ideas for the browser agent and computer use (D-011).
- Final product name (D-015). Folder and repo are `preclear`.
- Model choice for `vision` and `computer` roles (not Claude).

## Notes for the next agent
- Commit small and push often (owner target: 300 commits). Real changes only.
- `pnpm-workspace.yaml` has a `minimumReleaseAgeExclude` for one font package, added by pnpm 12 during install.
