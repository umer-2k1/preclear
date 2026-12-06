# Status

**Last updated:** 2026-12-06 · **Commits:** ~228 of the 300 target

## Done
- M0: accounts (Epic, Stedi, OpenCode Go, Neon), all tested.
- M0.5: UI mockup (`design/ui-mockup.html`) and docs.
- SPEC-001 repo scaffold: FastAPI (`api/`), web shell (`apps/web/`), live Integrations page.
- SPEC-002 data model: 11 tables on Neon via Alembic, live tests pass.
- SPEC-003 intake: Epic sandbox + seeded HAPI orders become cases. Dashboard and Cases pages show real data. **M1 done.**
- SPEC-004 coverage: real Stedi 270/271 per case, PA required / not required / unknown, `coverage_unknown` review for unknowns, eligibility line in the Cases table.
- SPEC-005 evidence: FHIR facts + LLM note facts with exact quotes, quote check, agent run and tool call records, case detail page. **M2 done.**
- SPEC-006 workflow: LangGraph graph (load → coverage → evidence), streamed run (`POST /api/cases/{id}/run`), assistant-ui agent thread on the case page with reasoning and tool calls, workflow graph page.
- SPEC-007 policy match: demo payer policies, `reasoning` model matches criteria to evidence with code guards, gaps become clinic tasks, `policy_match` graph node, criteria checklist on the case page. **M3 done.**
- GitHub: private repo `umer-2k1/preclear`, pushed.

## How to run
```bash
# API (terminal 1), from repo root
pnpm dev:api            # uvicorn on :8000, uses api/.venv (Python 3.13)

# Web (terminal 2), Node 22 (see .nvmrc)
nvm use && pnpm install && pnpm dev:web   # Vite on :5173, proxies /api
```
Tests: `cd api && .venv/bin/pytest` (unit) and `.venv/bin/pytest -m live` (Neon, sandboxes).
Demo data: `cd api && .venv/bin/python -m scripts.seed_hapi`, then "Import orders" on the Dashboard.

## In progress
- Nothing.

## Next step
1. Write and build SPEC-008: for cases in `stage=prepare`, build the request (Da Vinci PAS Claim bundle and an X12 278 view), stop at a human approval gate (LangGraph interrupt + checkpointer), then submit to a PAS mock API or a payer portal via the browser agent. Ready now: AUTH-1004, 1006, 1007.
2. Then SPEC-009 follow-up (pended, info request, denial, appeal).

## Waiting on owner
- Ideas for the browser agent and computer use (D-011).
- Final product name (D-015). Folder and repo are `preclear`.
- Model choice for `vision` and `computer` roles (not Claude).

## Notes for the next agent
- Demo reset: `cd api && .venv/bin/python -m scripts.reset_demo` is a dry run; `--yes` clears all cases and restarts at AUTH-1001. Last reset 2026-12-06: AUTH-1001/1002 Epic (payer unknown, review), AUTH-1003 and 1005 missing records (gaps), AUTH-1004/1006/1007 at prepare, AUTH-1008 X-ray (closed, no auth needed).
- Commit small and push often (owner target: 300 commits). Real changes only.
- `pnpm-workspace.yaml` has a `minimumReleaseAgeExclude` for one font package, added by pnpm 12 during install.
