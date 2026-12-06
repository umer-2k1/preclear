# SPEC-012 · Record and replay demo snapshots

- **Status:** done
- **Milestone:** M6
- **Owner:** agent
- **Related decisions:** D-001, D-025

## Goal
Anyone can put the demo into a known state in seconds, with no Epic, Stedi or LLM calls. A live portal run can be shown again and again.

## Scope
In: save the 12 demo tables and the browser screenshots to `api/demo/<name>/`; load a snapshot over the current data; make a copy of a snapshot with one case back at its submit gate.
Out: a hosted read-only build (the app still needs the API and Neon).

## Behavior
- `save <name>`: all rows, parents first, to `data.json` (datetimes as ISO, decimals as text), plus `api/data/screenshots/`.
- `load <name> --yes`: in one transaction, delete all demo rows, insert the snapshot with its ids, restart each identity column after the highest id and the case number sequence after the highest case. A failure rolls back. Without `--yes` it is a dry run.
- `rewind <from> <to> <case_id>`: pure copy. Drops what the case recorded after its submit gate opened (approval, submission, browser session, payer answer, submit agent run, later events). The gate review becomes pending. Other cases do not change.

## Snapshots in the repo
- `full-story`: all 8 cases after every path ran (PAS approve, pend and reply, deny and appeal, portal approve, gaps, no auth needed).
- `portal-ready`: the same, with AUTH-1003 (Maria Alvarez) waiting at the submit gate. Approve it and press Run agents to watch the browser agent.

## Acceptance criteria
- [x] Unit tests: rewind drops only the chosen case's later rows, needs a gate; types round trip.
- [x] `save`, `load`, `save` gives an identical file (252 rows, 12 tables).
- [x] After loading `portal-ready`, approve and run AUTH-1003: new rows get fresh ids, the portal run ends A1.

## Verification
2026-12-06. 84 unit tests pass. Round trip of `full-story` was byte-identical after JSON formatting. Loaded `portal-ready`, approved AUTH-1003, ran agents: browser session with 14 steps, A1. Loaded `portal-ready` again so the demo waits at the gate.
