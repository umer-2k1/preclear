# SPEC-011 · Audit replay and cost tracking

- **Status:** done
- **Milestone:** M6
- **Owner:** agent
- **Related decisions:** D-009, D-019, D-024

## Goal
A reviewer can replay every step of a case in order (agent runs, tool calls, human decisions, payer answers) and see what each agent cost in tokens, time and money.

## Scope
In: replay API and page, token and cost totals per agent and per case, cost estimate on every agent run, backfill script.
Out: record/replay build of the whole demo (a fixed copy of the data that runs without sandboxes). Screenshots of the browser agent (SPEC-009 adds them as `screenshot_ref`).

## Behavior
- Every `agent_runs` row gets `cost` from its model and tokens when it is saved (SQLAlchemy `before_insert`). Unknown model or no tokens → 0.
- `scripts/backfill_cost.py` fills old rows with cost 0 and tokens > 0. Safe to run again.
- Replay merges audit events and agent runs by time. An agent run sorts before the events it wrote at the same instant. Each step gets a number and seconds since the first step.
- The page plays the steps one at a time (0.7 s each), can pause, and has a slider to jump to any step. "All" shows every step.

## Interfaces
- `GET /api/cases/{id}/replay` → `{case, steps[], totals{runs, tokens_in, tokens_out, cost, latency_ms, by_node[]}}`
- `GET /api/costs` → totals for all runs, `by_node[]`, and `cases[]`
- `llm_roles.yaml` `prices:` map; `app/llm.py` `estimate_cost()`
- Web: `/audit` (`?case=AUTH-1007` picks a case)

## Acceptance criteria
- [x] Unit tests: cost estimate (known, prefixed, unknown model), replay order, totals per node.
- [x] Every new agent run has a cost without changes to each agent.
- [x] `/audit` shows KPIs, a case list with cost, the replay player and a cost table per agent.

## Verification
2026-12-06. 73 unit tests pass. Backfill updated 20 runs. `/api/costs`: 25 runs, 11.0k tokens in, 25.5k out, est. $0.053 for 5 cases. AUTH-1007 replay: 24 steps from `intake.case_created` to the appeal answer, est. $0.012. Checked in the browser: Replay plays step by step and the slider jumps.
