# SPEC-001 · Repo scaffold

- **Status:** in progress
- **Milestone:** M1
- **Related decisions:** D-006, D-007, D-009, D-013

## Goal
A working skeleton: the API starts, the web app starts, both talk to each other, and config comes from `.env`.

## Scope
In: `api/` (FastAPI, settings, health, logging), `apps/web/` (Vite React shell with routing and the sidebar layout from the mockup), pnpm workspace, Python venv, LiteLLM role config file, dev scripts.
Out: business features (later specs), payer portal app (SPEC-008).

## Behavior
- `api/` runs with `uvicorn app.main:app --reload` from `api/.venv` (Python 3.13).
- Settings load from the repo-root `.env` with pydantic-settings. A missing required value fails at startup with a clear message naming the variable.
- `GET /api/health` returns `{"status":"ok","version":...}`.
- `GET /api/health/integrations` checks Epic token, Stedi auth, OpenCode models, Neon, and returns one status per integration. Never returns secret values.
- `apps/web` runs with `pnpm dev`. Vite proxies `/api` to the API.
- The web shell has the sidebar, top bar and routes for every screen in the mockup (empty pages for now).
- LLM model roles live in `api/llm_roles.yaml`. Code refers only to role names.

## Interfaces
- Routes: `/api/health`, `/api/health/integrations`.
- Web routes: `/`, `/cases`, `/cases/:id`, `/review`, `/browser`, `/follow-up`, `/graph`, `/audit`, `/integrations`, `/tour`.

## Acceptance criteria
- [ ] `api` starts and `/api/health` returns 200.
- [ ] `/api/health/integrations` shows Epic, Stedi, OpenCode and Neon as `ok` with real keys.
- [ ] `pnpm dev` serves the shell; every sidebar link opens its route.
- [ ] Unit tests run with `pytest` and pass.
- [ ] No secret value in the repo (`git grep` for key prefixes is empty).

## Verification
To be filled when done.
