# How we work

## Spec-driven development

1. **Spec first.** Copy `specs/_template.md` to `specs/SPEC-NNN-short-name.md`. Fill goal, scope, behavior, acceptance criteria, open questions. Status `draft`.
2. **Agree.** Owner approves the spec. Status `approved`.
3. **Build.** Code only what the spec says. If reality differs, update the spec first.
4. **Verify.** Every acceptance criterion is checked (test, script or screenshot). Record how in the spec.
5. **Close.** Status `done`. Update `status.md`, `milestones.md`, and `decisions.md` if a decision was made.

## Doc rules

- `status.md` is updated at the end of every session. It must say: what is done, what is in progress, the exact next step, and any blockers.
- Decisions are append-only in `decisions.md`.
- No secret values in any doc or commit. Name the env var.
- Keep docs short. Tables over prose. Link instead of repeating.

## Code rules

- Python: pip + venv in `api/.venv`. Typed Pydantic models for every agent output.
- TypeScript: pnpm. Strict mode.
- Small, meaningful commits. Commit messages say what and why.
- Never commit `.env`, keys, or build output.
- Every agent output that states a fact must carry a source reference, or be marked unknown.

## Handoff to another agent

Point the agent at `AGENTS.md`. It lists the read order. The agent reads `status.md` first and continues from "Next step".

## Graphify (planned, D-014)

Once code exists: install Graphify, run it on the repo, and commit `graphify-out/` (except machine-specific files). Agents then read `graphify-out/GRAPH_REPORT.md` for a map of the code before searching files.
