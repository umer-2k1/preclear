# Preclear AI

Preclear AI is a prior authorization agent for specialty clinics. A doctor signs an order in the EHR. A team of agents takes the new order, checks if the payer needs prior auth, collects evidence from the chart, matches it to the payer's criteria, writes the request and sends it. A person approves every send. When the payer pends or denies, the agents draft the reply or the appeal.

This is a demo. Patients are synthetic and the payers are fictional. The integrations are real sandboxes where a free one exists.

## What happens to an order

| Step | Agent | What it does | Real or mock |
|---|---|---|---|
| 1 | Intake | Reads new orders and makes one case per order | Epic FHIR sandbox (SMART backend auth), HAPI FHIR |
| 2 | Coverage | Runs an X12 270/271 eligibility check, then reads the payer rule table for the CPT | Stedi test mode (real API, mock members) |
| 3 | Evidence | Pulls conditions, orders and notes. Each fact from a note must quote the note | LLM extract role, quote check in code |
| 4 | Policy | Matches each payer criterion to evidence. A gap becomes a task for the clinic | Fictional payer policies, LLM reasoning role with code guards |
| 5 | Prepare | Builds a Da Vinci PAS Claim bundle, an X12 278 view and a letter of medical necessity | Real standards, LLM letter |
| 6 | Human gate | A reviewer approves or rejects. Nothing is sent before that | Review row in Postgres |
| 7 | Submit | Sends once (idempotency key). PAS payers get an API call; payers with no API get a browser agent on their portal | Mock PAS API and a fictional portal in this API, Playwright |
| 8 | Follow-up | Answers a pend (A4) or appeals a denial (A3) from evidence, or asks the clinic for missing records | X12 306 review action codes |
| 9 | Scheduling | After an approval, books the procedure in the EHR with the auth number | FHIR Appointment on HAPI (rule-based, no model) |

Every agent run, tool call, human decision and payer answer goes into an append-only audit log. The Audit page replays a case step by step with tokens and estimated cost.

## Screens

- **Dashboard**: cases, KPIs, live agent activity. "Import orders" runs intake and the first agents.
- **Case**: the agent thread (reasoning, tool calls, results), criteria, request (letter, X12 278, PAS bundle), evidence, tasks, approval bar, payer answer, portal session replay.
- **Order entry** (demo EHR): the doctor's side. Pick a patient and a procedure, then sign the order.
- **Review queue**, **Payer follow-up**, **Browser sessions**, **Workflow graph**, **Audit replay**, **Integrations**, and a **Product tour** that links each step to a demo case.

## Stack

- Web: React, Vite, TypeScript, Tailwind, shadcn/ui, assistant-ui for the agent thread
- API: FastAPI, LangGraph (one graph, routed by case stage), SQLAlchemy, Alembic
- LLM: LiteLLM with OpenCode Go (OpenAI-compatible). Code asks for a role (`extract`, `reasoning`), and `api/llm_roles.yaml` maps roles to models
- Database: Neon Postgres
- Browser agent: Playwright (headless Chromium), DOM-based

## Run it

You need Python 3.13, Node 22 and pnpm.

```bash
cp .env.example .env
```

Fill in `.env`: OpenCode key, Neon URL, Stedi test key, and the Epic backend app values (see `docs/integrations.md`).

```bash
cd api && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
cd api && .venv/bin/python -m playwright install chromium-headless-shell
```

```bash
cd api && .venv/bin/alembic upgrade head
```

```bash
pnpm install
```

Start the API and the web app in two terminals:

```bash
pnpm dev:api
```

```bash
pnpm dev:web
```

Open http://localhost:5173.

### Live demo, from the doctor's order to the booked MRI

Start from an empty database, and seed the patient charts with no orders:

```bash
cd api && .venv/bin/python -m scripts.reset_demo --yes
```

```bash
cd api && .venv/bin/python -m scripts.seed_hapi --charts-only
```

1. **Order entry**: Maria Alvarez is selected. Click **Sign order**, then open the new case. The agents start by themselves.
2. Coverage, evidence and policy match run. The policy agent finds a gap: only 4 of 6 weeks of therapy are in the chart.
3. In **Add outside record**, add the note from the other clinic (the text is below). The agents continue by themselves: all criteria are met, and the request waits for approval.
4. Click **Live preview**, then **Approve**. Watch the browser agent fill the payer portal live (A1). Then the scheduling agent books the MRI.

The full script with what to say at each step is in [docs/demo-script.md](docs/demo-script.md).

Outside note for step 3:

```
Lakeview Physical Therapy progress note dated 2026-10-16. Patient Maria Alvarez. Completed physical therapy weeks 5 and 6; total 6 weeks of physical therapy since 2026-09-04 with home exercise program. Radicular pain persists, no lasting relief. Continues naproxen.
```

To seed all scenario orders at once instead, run `seed_hapi` without `--charts-only` and click "Import orders" on the Dashboard.

To load a recorded demo without calling any sandbox or model (`portal-ready` stops Maria's case at the approval gate; `full-story` has every path finished):

```bash
cd api && .venv/bin/python -m scripts.snapshot load portal-ready --yes
```

To start again from an empty database (dry run without `--yes`):

```bash
cd api && .venv/bin/python -m scripts.reset_demo --yes
```

## Tests

```bash
cd api && .venv/bin/pytest -m "not live"
```

`-m live` runs the tests that call Neon, Stedi and the LLM.

## Docs

The `docs/` folder is the shared context for people and agents. Start with `docs/status.md`, then `docs/architecture.md` and `docs/decisions.md`. Each feature has a spec in `docs/specs/` with its acceptance criteria and a record of how it was checked.

## Limits

- Not for real patient data. There is no HIPAA work in this demo.
- Payer policies, the PAS endpoint and the provider portal are fictional and run inside the API.
- Model cost is a list-price estimate, because OpenCode Go is a flat plan.
- Outside records are text for now. A vision model can turn PDFs into text later.
