# AGENTS.md

Entry point for any coding agent (Claude Code, Codex, Cursor, Gemini, others).

## Start here
1. Read `docs/status.md`. It says where the work stands and the exact next step.
2. Read `docs/README.md` and follow its read order.
3. Look at `design/ui-mockup.html` for the target UI.

## Project in one line
Preclear: AI agents that handle prior authorization from an Epic order to the payer decision, with a human approval gate. A portfolio demo with synthetic data. Details in `docs/context.md`.

## Rules
- Spec-driven: no feature code without a spec in `docs/specs/` (see `docs/workflow.md`).
- Update `docs/status.md` at the end of every session.
- Add decisions to `docs/decisions.md`. Append only.
- Never print, commit or paste secrets. They live in `.env` and `~/.config/preclear-epic-keys/`.
- Python: pip + venv. TypeScript: pnpm.
- All LLM calls go through LiteLLM model roles. No hard-coded model names in code.
- Fictional payer brands only. Synthetic data only.
- Every fact an agent stores needs a source reference, or must be marked unknown.
