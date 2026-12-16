# Decisions

Append only. To change a decision, add a new entry that supersedes the old one. Format: ID, date, decision, reason, status.

### D-001 · 2026-12-06 · Build a demo, not a product
The goal is a portfolio demo for healthcare founders. Realism and visible agent work matter more than scale or compliance. **Status:** active.

### D-002 · 2026-12-06 · Real where possible, mock where we must
Real: Epic sandbox, Stedi sandbox, NPPES, CPT/ICD-10 codes, Da Vinci PAS and X12 shapes, public payer policies. Mock: patients (synthetic), payer APIs and portals (fictional). **Status:** active.

### D-003 · 2026-12-06 · Fictional payer brands
Never copy a real insurer's portal or brand. Use Northwind Health, Summit Choice, Lakeshore HMO. Reason: credibility and no impersonation. **Status:** active.

### D-004 · 2026-12-06 · No compliance work
No HIPAA, BAA, PHI redaction or multi-tenancy. Synthetic data only. Human approval gate stays, because it is a product feature. **Status:** active.

### D-005 · 2026-12-06 · Free services only
Every external service must be free (sandbox or free tier). **Status:** active.

### D-006 · 2026-12-06 · React + Vite, not Next.js
Owner preference. Tailwind + shadcn/ui. React Hook Form + Zod for forms. pnpm. **Status:** active.

### D-007 · 2026-12-06 · Python FastAPI backend, Neon Postgres, no Docker
Owner preference. Pydantic for typed data. Neon replaces local Postgres. **Status:** active.

### D-008 · 2026-12-06 · LangGraph for orchestration
Fits the Python backend. `interrupt()` gives the human approval gate. Postgres checkpointer lets a case wait days. Graph can be shown in the UI. **Status:** active. Supersedes an earlier proposal for a hand-written state machine.

### D-009 · 2026-12-06 · LiteLLM with OpenCode Go, model roles
All LLM calls go through LiteLLM. Code uses role names (`reasoning`, `extract`, `vision`, `computer`). Models are set in one config file. Provider: OpenCode Go subscription. Do not use Claude models for the `vision` and `computer` roles (owner request). Final model choice is deferred. **Status:** active.

### D-010 · 2026-12-06 · assistant-ui for agent UI
Reasoning steps, tool calls and the thread use assistant-ui (https://www.assistant-ui.com/). Connection method to FastAPI + LangGraph to be decided in its spec. **Status:** active.

### D-011 · 2026-12-06 · Browser agent: Playwright + vision model + cursor overlay
Playwright (Python) is the control layer. A vision model handles changed layouts. The owner's cursor overlay is injected with an init script. Owner will add more ideas before this is built. **Status:** partly replaced by D-025 (no vision model in the first build).

### D-012 · 2026-12-06 · Epic backend app with JWKS on a public Gist
Backend Systems audience, JWT RS384. Public key served from a GitHub Gist. Private key outside the repo. **Status:** active.

### D-013 · 2026-12-06 · Spec-driven development, docs as shared context
Every feature starts as a spec in `docs/specs/`. Docs must let any agent (Claude, Codex, Cursor, others) continue without reading the code deeply. **Status:** active.

### D-014 · 2026-12-06 · Graphify for code context, after code exists
Use Graphify (knowledge graph of the repo for coding agents). Install and run it once the first code lands; an empty repo gives an empty graph. Commit `graphify-out/` except machine-specific files. **Status:** planned.

### D-015 · 2026-12-06 · Product name "Preclear" (working)
Owner did not want "Auth" in the name. Folder and docs use Preclear. Epic app is still named AuthPilot until renamed. **Status:** working name, confirm.

### D-016 · 2026-12-06 · Two FHIR sources: Epic sandbox and seeded HAPI
The Epic sandbox has real orders but no MRI orders and no Coverage, and our app cannot write to it. Intake reads Epic (real orders, mostly labs and X-rays that become skips or "no auth needed") and a seeded public HAPI FHIR server (our prior auth scenarios). Same FHIR code path for both. **Status:** active.

### D-017 · 2026-12-06 · "PA required?" from a payer rule table, not the 271
Stedi test mode returns only fixed mock members, and their 271s carry no usable prior auth indicator for imaging. The 271 decides "is the patient covered?". A small payer rule table (payer + CPT) decides "PA required?", with a source label on each rule. Any pair not in the table is "unknown" and goes to human review. Our fictional payers map to Stedi mock members. **Status:** active.

### D-018 · 2026-12-06 · OpenCode Go session header on every LLM call
OpenCode Go rejects chat calls without `x-opencode-session` ("cannot be routed efficiently"). Its docs ask clients to send one stable ID per conversation and their own User-Agent. `app/llm.py` sends `x-opencode-session: preclear-<case>-<node>` (one per agent run) and `User-Agent: preclear/0.1`. Owner confirmed 2026-12-06: keep OpenCode Go for this demo. Quota check: `GET https://opencode.ai/inference/go/v1/usage` (rolling 5 h, weekly, monthly). **Status:** active.

### D-019 · 2026-12-06 · assistant-ui via external store, thread built from saved records
The thread is read-only and built by the API from `audit_events`, `agent_runs` and `tool_calls`, so past runs and live runs look the same and nothing extra is stored. The web uses assistant-ui's `useExternalStoreRuntime` with our own message list. A run streams Server-Sent Events from FastAPI; the page refetches the thread on each event. The LangGraph graph only routes; agents stay plain services. **Status:** active.

### D-020 · 2026-12-06 · Fictional payer policies, LLM match with code guards
Fictional payers (D-003) get short fictional medical policies in code, labelled "Demo policy". The `reasoning` model matches each criterion to evidence. Code guards the output: unknown IDs are dropped, and "met" without a valid evidence ID becomes "unknown". Any gap creates a task; the case never moves on with a gap. **Status:** active.

### D-021 · 2026-12-06 · Approval gate lives in the database
A human approves every submission (D-001 demo, but the gate is real). The gate is a `reviews` row, not a LangGraph interrupt with a checkpointer. The graph ends at `human_review`; after approval the next run starts at `submit`. This survives server restarts, needs no extra tables and matches how the graph already routes from case stage and status. **Status:** active.

### D-022 · 2026-12-06 · PAS mock payer inside the API
No free real PAS endpoint accepts our fictional payers. A mock implements the Da Vinci PAS `Claim/$submit` shape and returns a `ClaimResponse` with X12 review action codes (A1, A3, A4) per payer and CPT, so the demo shows approved, pended and denied paths. It is labelled as a mock in the UI. **Status:** active.

### D-023 · 2026-12-06 · Outside records as text until a vision model is chosen
Owner asked the agent to proceed without blocking. Scanned PDFs need the `vision` role, and no non-Claude vision model is chosen yet. Staff add outside records as text (paste or .txt upload). They go through the same extract prompt and quote check as chart notes, with source `upload:CaseDocument/<id>`. A vision step can later turn a PDF into this text without changing the rest. **Status:** active.

### D-024 · 2026-12-06 · Model cost is a list-price estimate
OpenCode Go is a flat monthly plan, so there is no cost per call to read back. Each agent run stores tokens in and out. A price table in `llm_roles.yaml` (USD per 1M tokens, per model) turns tokens into an estimated cost when the `agent_runs` row is saved. The UI labels it "Est. cost". The prices are estimates for the demo; change them in the YAML, no code change. **Status:** active.

### D-025 · 2026-12-06 · Browser agent is DOM-based on a fictional portal
Owner asked the agent to finish without blocking, and no non-Claude `computer` or `vision` model is chosen. Payers with no PAS API (in the demo, Northwind Health) get the request through a fictional provider portal that this API serves at `/portal/northwind` (labelled "Demo portal · fictional payer", test login from config). The Submit agent picks the channel by payer. The browser agent is Playwright (headless Chromium). It finds fields by their visible label and buttons by their name, the same way a person reads the page, so it needs no model. An init script draws a "Preclear agent" cursor, and every step saves a screenshot to `api/data/screenshots/<session>/NN.png` (git-ignored). Steps are stored in `browser_sessions`; the password is never stored, only "••••••". A `computer` model can later handle portals whose labels change, without changing the rest. **Status:** active.

### D-026 · 2026-12-07 · Demo EHR order entry and a rule-based scheduling agent
Owner asked to see the whole story live, from the doctor's order to the booked MRI. The Epic sandbox is read-only (D-016), so the doctor signs the order on a small "Order entry · demo EHR" page that writes a FHIR ServiceRequest to the seeded HAPI server; intake then reads it like any other order. After an A1, a new `schedule` stage runs a scheduling agent. It needs no model: it books the first weekday 09:00 slot at least 3 days ahead and writes a FHIR Appointment (status `booked`) to HAPI. For Epic patients it records the slot and leaves the booking to staff. **Status:** active.

### D-027 · 2026-12-07 · Plain language first, technical detail on request
Owner feedback: the dashboard and the agent thread were full of jargon (codes, standards, decision IDs) and the tool calls showed raw JSON, so a founder could not follow the demo. The UI now speaks plain language by default: each agent step is a card with a plain title, a summary, a tone and the real result. Codes stay visible, but always with their meaning next to them. Standards, JSON, models and tokens stay one click away under "Technical details", for technical reviewers. The cards are built by the API from saved records (D-019), so a past run and a live run look the same. **Status:** active.

### D-028 · 2026-12-07 · Agents continue after a human step; live browser video
Owner feedback after the full demo: a human step (sign, add the missing record, approve) should hand the case straight back to the agents, and the insurer website step should be visible live, not only as a replay. The API now starts the next run itself, in the background, after each human step. The one-run-per-case lock stays. Each case has a live event channel in memory; the case page listens to it over Server-Sent Events, so a run looks the same whether a click or a human step started it. The browser agent stays Playwright (D-025). It sends the Chromium screencast (JPEG frames over CDP) to the same channel, types one character at a time and pauses between steps, so a person can follow. The owner suggested Vercel agent-browser, which also streams its view; Playwright's screencast gives the same result without replacing a working agent. The channel lives in one API process; several API workers would need a shared channel (for example Redis). **Status:** active.

## D-029: Product name is "Preclear AI"

- Date: 2026-12-08
- Decision: The product name is **Preclear AI**. Short form "Preclear" stays fine in running text.
- Why: The owner wanted the name to show that the work is automated. "Auth" names were rejected because they sound like login and security. "ClearFlow AI" was rejected because it is generic and likely taken in healthcare.
- Applied to: sidebar wordmark, browser tab title, README, product tour, launch film open and end card.
- Open: trademark and domain search not done yet.
### D-030 · 2026-12-08 · Public landing page at `/`, dashboard at `/dashboard`
Owner asked for a landing page that tells the story (problem, manual workflow, browser agent, integrations, impact, demo) with "Book a call" (Cal.com) and "Get started" (the real dashboard). The landing page takes `/`, and the dashboard moves to `/dashboard`, so the public URL opens on the story. Other app routes stay the same. Impact numbers are illustrative estimates with the assumptions shown on the page, until a pilot clinic gives measured results. The demo video is launch film V3, kept in `apps/web/public/media/` so the page works offline. **Status:** active.

### D-031 · 2026-12-08 · Free deploy: Vercel for the website, a Hugging Face Docker Space for the API
The owner wants a working public app with no paid service. Vercel Hobby hosts the website. The API needs a long-running process (background agent runs, an in-memory live channel, Chromium, screenshots on disk), so it runs as a Docker Space on Hugging Face (free CPU, 16 GB RAM) instead of Vercel functions, which would need those parts rewritten. Railway, Fly.io and Render were rejected (no free plan, or 512 MB RAM and sleep). Neon stays the database.
- Trade-offs: the Space sleeps after about 48 hours with no visits; its disk resets on restart, so only the bundled demo screenshots survive; local dev and the live site share one database.
- A demo key guards write actions so strangers cannot spend the LLM and Stedi quota.

### D-032 · 2026-12-08 · API on Render free instead of a Hugging Face Space
Hugging Face now needs a paid PRO plan for Docker Spaces (402 on create), so D-031's API host is replaced by a Render free web service, deployed from `render.yaml`. No card is needed. Limits: 512 MB RAM, 0.1 CPU, sleep after 15 minutes idle with about 1 minute to wake, disk reset on restart. Reads work well; a live browser agent run may be slow or run out of memory, so the Loom recording uses the API on the owner's Mac.

### D-033 · 2026-12-08 · API through a free ngrok domain, from the owner's Mac
Render now asks for a card for any service, and Cloudflare quick tunnels do not support SSE (named tunnels need a paid domain). The owner wants no card and no cost, so the API runs on the owner's Mac and is published at a free static ngrok domain. The website on Vercel calls it directly.
- Trade-offs: the live API works only while the Mac runs `scripts/serve-public.sh`; free ngrok allows 1 GB and 20,000 requests a month; ngrok's browser warning page is skipped with a header, so the live channel and screenshots load through fetch.

### D-034 · 2026-12-16 · Render free as an always-on fallback behind the Mac/ngrok API
D-032's Render free deploy runs the API read-only, 24/7, with a `DEMO_KEY` the public site never receives (write actions stay 401). The website probes the Mac/ngrok API first (2.5s timeout) and only switches to Render if it doesn't answer, so a live browser-agent run still happens when the owner's Mac is up, and visitors see real finished cases instead of a broken page when it is not. Fixed along the way: `playwright install --with-deps chromium` missed `libatomic1` on the `python:3.13-slim` base image; the Dockerfile now installs it explicitly via apt.
- No visitor-facing message about which backend answered. A silent GA event (`backend_fallback`) marks it for the owner only.
- `deploy-web.sh` now takes the Render URL as a third argument (`VITE_API_BASE_FALLBACK`).

### D-035 · 2026-12-17 · Render write actions opened to the public; `DEMO_KEY` gate dropped
D-031's demo-key gate on write actions (Sign order, Approve, Run agents) existed to stop a stranger from spending the owner's OpenCode (LLM) and Stedi quota. The owner has an unlimited OpenCode subscription and Stedi only ever runs in sandbox mode, so that cost risk does not apply. The owner wants the whole workflow public, so founders they send the site to can try it themselves with no login and no key. `DEMO_KEY` is now blank in Render's environment (the guard in `api/app/main.py` is a no-op when it is falsy); the owner's Mac never had this gate either. A one-time "unlock the browser" mechanism (a URL link, then a Settings password box) was built and then removed once this decision was made — see the commit history around this date if it needs to be revived later.
- Visibility instead of gating: Render's own Logs tab already lists every request with the real visitor IP (the Dockerfile's `--forwarded-allow-ips='*'` makes this correct, not Render's proxy IP); the app's own `/audit` page already tracks tokens/cost per case. No new logging was built.
- Four throwaway cases created while testing this on the live deploy (`AUTH-1002` through `AUTH-1006`) were deleted from the shared Neon database afterward; `AUTH-1001` is the only case that predates this work.
- If abuse ever becomes a real problem, the fix is to set `DEMO_KEY` again in Render's environment, not to rebuild the removed unlock UI.

### D-036 · 2026-12-17 · Confirmed: Render free's 512 MB crashes the browser agent; accepted as-is
D-032 flagged, but never tested, whether Render's free plan could run the real Chromium/Playwright step (only "Northwind Health" cases reach it). Tested live: fixed two real bugs along the way (`pw.chromium.launch()` had no Docker-safe flags; `submit_on_portal` and the OpenCode `complete()` call both had no timeout), but the real cause showed up in Render's own logs — the whole container crashes and restarts right after the agent opens the insurer portal page (`GET /portal/northwind/login` immediately followed by `Instance ... restarted`, twice, reproduced on two separate cases). This is Render killing the process for memory, not a catchable exception, so no amount of try/except or asyncio timeout fixes it.
- Owner's call: this is fine for showing founders the product now. Every other payer (the mock PAS path, no browser) already works reliably on Render, confirmed across many live tests this session.
- A case that reaches this step on Render is left permanently stuck (`agent_working`, no error, since the crash kills the process before it can write one); clean these out of the shared Neon database directly (`DELETE FROM audit_events ... ; DELETE FROM cases ...`, `audit_events` lacks `ON DELETE CASCADE` so it goes first) rather than leaving them visible to visitors.
- If this needs fixing later: a paid Render plan with more RAM, a stronger free host (Oracle Cloud Always Free was the candidate raised earlier), or keep this one payer's live-browser demo on the owner's Mac while everything else stays on Render. The two timeout/launch-flag fixes stay regardless — real bugs, just not the cause here.
