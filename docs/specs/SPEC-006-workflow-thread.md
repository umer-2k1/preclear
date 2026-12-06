# SPEC-006 · LangGraph workflow and the agent thread

- **Status:** in progress
- **Milestone:** M3
- **Related decisions:** D-008 (LangGraph), D-010 (assistant-ui), D-018, D-019

## Goal
One LangGraph graph runs a case through its agents: coverage → evidence → (policy match, SPEC-007). The case page shows what each agent did as a thread (assistant-ui): reasoning, tool calls with inputs and results, and the decision. A run streams live.

## Scope
In: case graph, streamed run endpoint, thread API built from saved records, assistant-ui thread on the case page, model reasoning capture, workflow graph page.
Out: policy match node (SPEC-007), human approval interrupts and checkpointer (SPEC-008).

## Graph (`api/app/workflow/graph.py`)
- State: `case_id`, `stage`, `status`, `steps` (list of node names run).
- Nodes: `coverage` (wraps `coverage.service.run_case`), `evidence` (wraps `evidence.service.run_case`).
- Router (entry and after every node) reads the case from the DB:
  - `stage=coverage, status=agent_working` → `coverage`
  - `stage=evidence, status=agent_working` → `evidence`
  - anything else → END (human gate, closed, missing records, or policy match not built yet).
- The graph holds no business logic. Agents stay plain services, so they are unit-testable alone.
- Each node writes a custom stream event `node_started` before work.

## API
- `POST /api/cases/{id}/run` → `text/event-stream`. Events: `run_started`, `node_started {node}`, `node_finished {node, summary}`, `run_finished {stage, status}`, `error {message}`.
- `GET /api/cases/{id}/thread` → messages for the thread, built from `audit_events`, `agent_runs` and `tool_calls` (no new tables).
- `GET /api/workflow/graph` → nodes and edges of the compiled graph.

## Thread messages
One assistant message per agent step, oldest first. Parts (assistant-ui `ThreadMessageLike`):
- `reasoning`: the agent's steps. For rule-based agents (intake, coverage) this is a fixed explanation built from the saved data, labelled as rules. For LLM calls it is the model's own reasoning text when the model returns it.
- `tool-call`: `toolName`, `args`, `result` for each FHIR read, Stedi call, rule lookup and LLM extraction.
- `text`: the outcome in one sentence.
Message metadata: agent name, time, model, tokens.

## Acceptance criteria
- [ ] Unit test: router picks coverage, evidence or END from stage and status.
- [ ] Unit test: thread builder turns audit events and tool calls into messages with the right parts.
- [ ] Live: a run on a fresh case streams node events and ends at policy match (or a gate).
- [ ] Case page shows the thread with reasoning, tool calls (args and results) and outcomes. "Run agents" button streams progress.
- [ ] Workflow graph page shows the nodes and edges from LangGraph.

## Verification
(filled when done)
