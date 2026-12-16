# Status

**Last updated:** 2026-12-17 · **Commits:** 515 (300 target reached)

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
- SPEC-008 request and submit: PAS bundle, X12 278 view, LLM letter, human approval gate in the DB (D-021), mock PAS payer (D-022), send once with an idempotency key.
- SPEC-010 follow-up: outside records as text (D-023), info replies and appeals drafted from evidence, approval gate for each, `/follow-up` page. **M5 done.**
- SPEC-011 audit replay and cost: `/audit` replay player, tokens and estimated cost per agent and case (D-024).
- SPEC-009 portal and browser agent: fictional Northwind Health portal in the API, Playwright agent by field label with cursor overlay and screenshots (D-025), `/browser` page and case panel. **M4 done.**
- SPEC-012 demo snapshots: `scripts.snapshot` save, load, rewind; `api/demo/full-story` and `api/demo/portal-ready` (loaded now).
- SPEC-013 order entry and scheduling: `/ehr` Order entry page (demo EHR, D-026) writes the doctor's order to HAPI and intake takes it at once; after an A1 the scheduling agent books the procedure as a FHIR Appointment. `seed_hapi --charts-only` gives charts with no orders.
- SPEC-014 plain-language UI (D-027): each agent step is a card in plain words on the case page. The Rules card puts each insurer rule next to the chart quotes, with met or missing and the reason. Codes show with their meaning. JSON stays behind "Technical details". Dashboard has four plain numbers.
- SPEC-015 (D-028): the agents continue by themselves after each human step (sign the order, add the missing record, approve). The case page listens to a live channel. "Live preview" opens a panel from the left with the browser agent's screen, live. Demo script: `docs/demo-script.md`.
- UI: grids use `minmax(0,1fr)` so nothing runs off the screen at 860 to 1280 px; wide-only table columns.
- Polish: product tour (`/tour`), README.
- GitHub: private repo `umer-2k1/preclear`, pushed.

## How to run
```bash
# API (terminal 1), from repo root
pnpm dev:api            # uvicorn on :8080, uses api/.venv (Python 3.13)

# Web (terminal 2), Node 22 (see .nvmrc)
nvm use && pnpm install && pnpm dev:web   # Vite on :5173, proxies /api. Landing page at /, dashboard at /dashboard
```
Tests: `cd api && .venv/bin/pytest` (unit) and `.venv/bin/pytest -m live` (Neon, sandboxes).
Live demo from the doctor's order: `reset_demo --yes`, `seed_hapi --charts-only`, then sign an order on `/ehr` and press Run agents on the case. Old way: `seed_hapi` (orders included), then "Import orders" on the Dashboard.

## Done (launch film)
- Product name final: **Preclear AI** (D-029). Sidebar, tab title, README, tour and film updated.
- Launch film v2: `video/launch-film` (HyperFrames). 58 s, ImagineArt-style, owner's funky track, teal only. Rebuild with `python3 tools/v2.py`, render to `renders/` (git-ignored).
- Launch film v3: `video/launch-film-v3`. 72 s. Adds the problem montage, integrations hub, document reading, browser agent on an insurance portal, and a "Book a call" CTA. Rebuild with `python3 tools/v3.py`. v2 unchanged.
- Landing page (SPEC-016): `/` is a case-study landing page for the end-to-end workflow. The demo video sits right under the hero; an "Inside the product" section shows 4 real app screens (captured from the `full-story` snapshot). It is prerendered at build, with llms.txt, llms-full.txt, JSON-LD, robots.txt for AI bots and Ask AI links. The dashboard moved to `/dashboard`. Metrics are estimates. Set `SITE_URL` at build for the sitemap and canonical link.
- Deploy (SPEC-017): website at https://preclear.umer2k1.com (Vercel, also preclear-ai.vercel.app). API from the owner's Mac through ngrok at https://lego-credible-both.ngrok-free.dev: start it with `scripts/serve-public.sh lego-credible-both.ngrok-free.dev`. Redeploy the website with `scripts/deploy-web.sh https://lego-credible-both.ngrok-free.dev https://preclear.umer2k1.com`. Demo key in `.env.public` (git-ignored).
- Launch film v4: `video/launch-film-v4`. 67 s. New look from the open-design.ai and motionvideo.xyz references: dark open, tilted card walls, one evidence-chain panel with tool steps, portal zoom, serif type. Rebuild with `python3 tools/v4.py`. v2 and v3 unchanged.
- Preclear AI added to the owner's portfolio (umer2k1.com): project card, case study, and a no-fluff article at `/blog/preclear-ai-prior-authorization-agent` using real AMA 2024/2025 prior-auth survey numbers (39-40 requests and 13 hours/week per doctor, 93% report care delays). No invented metrics.
- GA4 added to the landing page (same property as umer2k1.com, `G-LJ51DR243N`, filter by hostname), with click events on "Book a call", the demo film and the YouTube walkthrough.
- YouTube walkthrough embedded on the landing page (click-to-load, youtube-nocookie).
- "Get started" buttons removed from the landing page (all 4). "Book a call" is now the one CTA; it got the old primary styling and shows in the header on mobile too. Two smaller `/dashboard` links stay (steps section, footer).
- **Render as an always-on fallback (D-034):** `preclear-api` runs on Render's free plan 24/7. Fixed a Playwright/Chromium build failure on Render (`libatomic1` missing on `python:3.13-slim`; added to the Dockerfile). The website now probes the Mac/ngrok API first (2.5s timeout) and falls back to Render only if it doesn't answer, so visitors always see a working dashboard with real finished cases, even when the owner's Mac is off. `deploy-web.sh` takes the fallback URL as a third argument. No visitor-facing message about which backend answered; a silent `backend_fallback` GA event marks it for the owner.
- **Write actions opened to the public on Render (D-035):** `DEMO_KEY` is blank in Render's environment, so Sign order / Approve / Run agents all work for any visitor with no login, confirmed live with a zero-header curl request. The owner's unlimited OpenCode subscription and Stedi's sandbox-only mode mean the cost risk D-031's gate existed for doesn't apply here. Visibility comes from tools that already exist: Render's Logs tab (real visitor IP, via the Dockerfile's `--forwarded-allow-ips`) and the app's own `/audit` page (tokens/cost per case) — nothing new was built for monitoring.

## In progress
- Nothing.

## Next step
All planned specs are done. Ideas for later (owner to choose):
1. A `computer` or `vision` model for portals whose labels change, and for scanned PDFs (D-023, D-025).
2. Portal quirks from the first plan: TOTP sign in, session timeout, layout change.
3. Oracle Cloud Always Free as a stronger always-on host if the owner accepts a $1 non-charged card hold (would remove the Mac/ngrok dependency for the live agent too).
4. Not yet confirmed: whether Render's 512 MB/0.1 CPU can run the real Chromium/Playwright browser-agent step (only "Northwind Health" payer cases route through it) without running out of memory.

## Waiting on owner
- Ideas for the browser agent beyond D-025 (D-011).
- Trademark and domain check for "Preclear AI". Folder and repo stay `preclear`.
- Model choice for `vision` and `computer` roles (not Claude).

## Notes for the next agent
- Demo reset: `cd api && .venv/bin/python -m scripts.reset_demo` is a dry run; `--yes` clears all cases and restarts at AUTH-1001. Last reset 2026-12-06. State now: AUTH-1001/1002 Epic (payer unknown, review); AUTH-1003 Maria approved via the Northwind portal (browser session 1); AUTH-1004 approved via PAS; AUTH-1005 missing records (PT evaluation gap); AUTH-1006 pended then approved after reply; AUTH-1007 denied then overturned on appeal; AUTH-1008 X-ray, no auth needed. State on 2026-12-07: reset, then charts only (no open orders), ready for a live demo from the Order entry page. Snapshot `portal-ready` gives the old state with AUTH-1003 at the submit gate. `scripts.snapshot load full-story --yes` gives the finished state.
- Commit small and push often. Real changes only.
- Browser agent screenshots are in `api/data/screenshots/` (git-ignored). `reset_demo` does not delete them.
- `pnpm-workspace.yaml` has a `minimumReleaseAgeExclude` for one font package, added by pnpm 12 during install.
