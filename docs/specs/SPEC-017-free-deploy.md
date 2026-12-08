# SPEC-017 · Free public deploy: Vercel website, API through ngrok

- **Status:** done
- **Milestone:** Launch
- **Owner:** Muhammad Umer
- **Related decisions:** D-031, D-032, D-033

## Goal
Put the working application online with no paid service. Visitors open the landing page and the dashboard, and the agents (including the browser agent) run on the live API.

## Scope
In:
- Website (`apps/web`) on Vercel Hobby (free). It calls the API at `VITE_API_BASE`.
- API (`api`) runs on the owner's Mac and is reachable at a free static ngrok domain (`scripts/serve-public.sh`). The Docker image (`deploy/api`, `render.yaml`) stays for a future host.
- Database stays on Neon (free), the same one used now.
- Config from environment variables: Epic private key as text, CORS origins, portal and mock PAS URLs, demo key.
- A demo key on write actions, so strangers cannot spend the LLM and Stedi quota.
- Demo screenshots bundled in the image and copied to disk at startup.

Out:
- Paid hosting, custom domain, user accounts, a separate production database.

## Behavior
1. Vercel serves the prerendered landing page at `/` and the SPA for all other routes.
2. The web app sends every API call, the live channel (SSE) and screenshot images to `VITE_API_BASE` (empty in local dev, so the Vite proxy still works).
3. The API allows CORS from `CORS_ORIGINS` (comma list) plus `http://localhost:5173`.
4. If `DEMO_KEY` is set, any non-GET request under `/api/` needs the header `X-Demo-Key`. Without it the API returns 401. GET requests, `/portal/*` and `/mock/pas/*` stay open (the browser agent and the request agent call them).
5. On a 401, the web app asks for the demo key once, keeps it in localStorage and retries.
5a. For a remote API, every request sends `ngrok-skip-browser-warning`. The live channel uses a fetch-based EventSource and screenshots load as blobs, because native EventSource and `<img>` cannot send headers.
6. The browser agent and the request agent reach the mock portal and mock PAS inside the same container (`PORTAL_BASE_URL`, `PAS_BASE_URL` point to `http://localhost:7860`).
7. At startup, if the screenshots folder is empty, the API copies the bundled demo screenshots into it. Screenshots of new runs live until the service restarts or sleeps.
8. Secrets are typed by the owner into Render's Blueprint form (`sync: false` in `render.yaml`). They are never in the repo or the image.

## Interfaces
- Settings: `epic_private_key` (PEM text), `cors_origins`, `demo_key`. `epic_private_key_path` becomes optional.
- `apps/web/src/lib/api.ts`: `apiUrl(path)`, demo key header and prompt.
- `deploy/api/Dockerfile`, `render.yaml`, `.dockerignore`, `scripts/deploy-web.sh`.
- `apps/web/vercel.json`.

## Acceptance criteria
- [x] Local dev works as before (`pnpm dev:api`, `pnpm dev:web`), with no new env vars needed.
- [x] The public API (Mac through ngrok) answers and `GET /api/health` returns ok.
- [x] The Vercel site shows the landing page, and `/dashboard` lists cases from Neon.
- [x] A POST without the demo key returns 401. With the key it works.
- [ ] A browser agent run works on the live site and its screenshots load.

## Verification
- 2026-12-08: API tests pass (107). Web build and lint pass.
- Local API with `DEMO_KEY`: GET 200, POST without key 401, wrong key 401, right key passes; CORS preflight allows the site origin.
- Through ngrok: `/api/health` 200; preflight 200 with the site origin; `/api/cases/AUTH-1003/live` 200 (ngrok request log).
- https://preclear-ai.vercel.app and https://preclear.umer2k1.com: `/`, `/dashboard`, `/cases/AUTH-1003`, `/llms.txt`, `/sitemap.xml` return 200. In a browser the dashboard lists cases and the insurer website replay shows its screenshot.
- Not checked yet: a full live agent run with the browser agent on the public site.

## Open questions
- The live site and local dev share one Neon database. A local reset changes the live demo. A Neon branch (free) can split them later.
