# Architecture

## Tech stack

| Layer | Choice | Notes |
|---|---|---|
| Frontend | React + Vite + TypeScript | pnpm. No Next.js (D-006). |
| UI kit | Tailwind CSS + shadcn/ui | |
| Agent UI | assistant-ui | Reasoning, tool call cards, thread, composer (D-010). |
| Forms | React Hook Form + Zod | |
| Backend API | Python + FastAPI | pip + venv. Pydantic for data checks (D-007). |
| Orchestration | LangGraph (Python) | Postgres checkpointer, `interrupt()` for human approval (D-008). |
| LLM access | LiteLLM | Named model roles; provider is OpenCode Go (D-009). |
| Database | Neon Postgres (cloud) | No local Docker (D-007). |
| Browser agent | Playwright (Python), DOM-based by field label | Cursor overlay injected by init script. No vision model yet (D-025). |
| EHR | Epic on FHIR sandbox, R4, backend app | JWT client credentials. |
| Extra FHIR data | Public HAPI FHIR test server + seed script | For messy synthetic patients. Backup: Medplum. |
| Eligibility | Stedi sandbox (X12 270/271 JSON API) | |
| Payer API | Mock Da Vinci PAS router inside FastAPI | |
| Payer portal | Server-rendered pages in the API at `/portal/northwind`, fictional brand | D-025 |

## Components

```mermaid
flowchart LR
  subgraph Web[apps/web · React]
    UI[Dashboard, Case, Review, Browser, Audit]
  end
  subgraph API[apps/api · FastAPI]
    R[REST + SSE]
    G[LangGraph workflow]
    T[Tools: epic, stedi, pas, portal, vision]
    L[LiteLLM router]
  end
  DB[(Neon Postgres)]
  EPIC[Epic FHIR sandbox]
  HAPI[HAPI FHIR test server]
  STEDI[Stedi sandbox]
  PAS[Mock PAS router]
  PORTAL[Fictional portal /portal · in API]
  OC[OpenCode Go models]

  UI <-->|REST + SSE| R
  R --> G --> T
  G <--> DB
  T --> EPIC & HAPI & STEDI & PAS
  T -->|Playwright| PORTAL
  T --> L --> OC
```

## Runtime flow

0. In the demo, the doctor signs the order on the Order entry page (demo EHR, D-026). It is written to HAPI and goes straight to intake.
1. A poller (or the "New case" button) finds a new order in Epic or HAPI and starts a LangGraph run with the case ID as `thread_id`.
2. Each node is one agent role. It calls tools and the LLM through LiteLLM, and writes typed output (Pydantic) to the graph state.
3. After every node, the checkpointer saves state in Postgres. Each agent event is also written to `audit_events`.
4. The API streams events to the UI with Server-Sent Events. assistant-ui renders them as messages, reasoning and tool cards.
5. At `human_review`, the graph calls `interrupt()`. The UI shows the approval card. "Approve" resumes the graph.
6. The Submit agent chooses the PAS API or the browser agent by payer (`channel_for`). The browser agent saves a screenshot at each step.
7. `follow_up` runs on a schedule until the payer decides.
8. After an approval (A1), the scheduling agent books the procedure as a FHIR Appointment with the auth number (SPEC-013).

## Graph nodes

`intake → coverage → evidence → (vision) → policy_match → prepare → human_review → route → execute → verify → follow_up → decision`

Built graph (SPEC-006 to SPEC-013): `load → coverage → evidence → policy_match → prepare` (ends at the DB approval gate, D-021), then a new run `submit → follow_up | schedule`.

Branches: `coverage` can close the case (no auth needed). `follow_up` loops on pended / info request, with a `human_reply` gate. `decision` on denial goes to an appeal draft and a human gate.

## Repo layout (planned)

```
preclear/
  AGENTS.md            entry point for any coding agent
  docs/                project context (this folder)
  design/              UI mockup
  apps/
    web/               React + Vite dashboard (pnpm)
  api/                 FastAPI + LangGraph (venv)
    app/
      workflow/        LangGraph graph, SSE stream, thread builder
      intake/ coverage/ evidence/ policy/ request/ followup/   one folder per agent
      browser/         Playwright portal agent
      portal/          fictional payer portal (mock)
      mock_payer/      PAS mock (mock)
      audit/           replay timeline and cost totals
      llm.py           LiteLLM roles and cost estimate
      db/              models; migrations in api/alembic
    scripts/           seed HAPI, reset demo, backfill cost
  .env.example
```

## Live, record and replay modes

- **Live:** run locally, real agent runs.
- **Record:** every run saves events and screenshots.
- **Replay:** a static build of `apps/web` plays a recorded run. Hosted free (for example Vercel) for founders.


## Workflow and thread (SPEC-006)
- `api/app/workflow/graph.py`: LangGraph `StateGraph`. Nodes `load`, `coverage`, `evidence`. A router reads the case stage and status after each node. Agents are plain services the nodes call.
- `POST /api/cases/{id}/run` streams Server-Sent Events from `GRAPH.astream(stream_mode=["custom", "updates"])`.
- `GET /api/cases/{id}/thread` builds assistant-ui messages from `audit_events`, `agent_runs`, `tool_calls` (`app/workflow/thread.py`).
- Web: `components/thread/AgentThread.tsx` uses `useExternalStoreRuntime` (read-only). `useCaseRun` reads the stream and refetches the thread on each node.
