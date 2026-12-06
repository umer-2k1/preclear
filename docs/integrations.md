# Integrations

All secrets live in `.env` (git-ignored). This file names the variables, never the values. Template: `.env.example`.

## Epic on FHIR (EHR) · working

- Account: fhir.epic.com, app "AuthPilot" (rename pending), audience **Backend Systems**, use case General.
- FHIR R4, SMART v1 scopes, unconstrained FHIR IDs.
- Auth: JWT client credentials, **RS384**, signed with a private key.
- Keys: `~/.config/preclear-epic-keys/` (outside the repo): `privatekey.pem` (secret), `publickey509.pem`, `jwks.json`.
- Public JWKS hosted as a public GitHub Gist (URL in `EPIC_JWKS_URL`). Key ID in `EPIC_KID`.
- Env: `EPIC_CLIENT_ID` (non-production client ID), `EPIC_KID`, `EPIC_PRIVATE_KEY_PATH`, `EPIC_JWKS_URL`, `EPIC_TOKEN_URL`, `EPIC_FHIR_BASE`.
- Verified 2026-12-06: token issued, `Patient/erXuFYUfucBZaryVksYEcMg3` (Camila Lopez) read with 200.
- Incoming APIs selected (R4): Patient, ServiceRequest (Orders), Coverage, Condition.Search (Problems, Encounter Diagnosis), Procedure.Search, MedicationRequest.Search, Observation.Search (Labs, Vitals), Encounter, DocumentReference (Clinical Notes), Binary.Read (Clinical Notes), DiagnosticReport.Search (Results), Practitioner.Read (Organizational Directory), Organization.Read.
- Gotchas: a new app or key takes up to 1 hour to activate (`invalid_client` until then). Saving the app again can restart that timer. Sandbox apps stay in "Draft"; that is normal. JWT `exp` must be at most 5 minutes after `iat`.
- Limits: sandbox patients are fixed and read-only for our use. Messy scenarios come from HAPI.
- Data found (2026-12-06): real `ServiceRequest` orders exist (chest X-rays, labs, tissue exam, cast application), **no MRI orders**, **no Coverage** for the test patients. So Epic cases show payer "Unknown" (D-016).
- Scanned patients are listed in `api/app/fhir/sources.py` (`EPIC_PATIENTS`).

## Stedi (eligibility) · working

- Free sandbox account, test API key (`STEDI_API_KEY`, starts with `test`).
- Endpoint: `POST https://healthcare.us.stedi.com/2024-04-01/change/medicalnetwork/eligibility/v3`, header `Authorization: <key>`.
- Test mode accepts only Stedi's **mock requests** (predefined payers and members). Mock requests are free.
- Verified 2026-12-06: key accepted (empty body returned a field error, not an auth error).
- Only service type code `30` works in test mode. Provider NPI `1999999984` passes the check digit.
- The newer `2026-06-01/eligibility-check` endpoint rejects the mocks ("Member is not in the model"). We use the `v3` endpoint.
- Fictional payer → mock member map: Northwind Health → Humana (61101), Summit Choice → Aetna (60054), Lakeshore HMO → Ambetter (68069). See SPEC-004.
- Mock 271s carry no usable prior auth indicator, so "PA required?" uses a payer rule table (D-017).

## OpenCode Go via LiteLLM (LLM) · working

- Subscription key in `OPENCODE_API_KEY`.
- Base URL `OPENCODE_BASE_URL=https://opencode.ai/inference/go/openai/v1` (OpenAI-compatible). The older `zen/go/v1` URL is outdated.
- Chat calls need header `x-opencode-session` (stable ID per conversation) or they fail with 400. We also send `User-Agent: preclear/0.1` (D-018).
- Quota: `GET https://opencode.ai/inference/go/v1/usage` with the same key. Shows rolling 5 h, weekly and monthly percent used.
- Verified 2026-12-06: `deepseek-v4.1-flash` (role `extract`) returns JSON facts, about 10 s per note.
- Verified 2026-12-06: `/models` returned 38 models (DeepSeek, Qwen, GLM, Kimi, Gemini, GPT, MiniMax and others).
- Model roles (set in the LiteLLM config, change without code changes):

| Role | Use | Model |
|---|---|---|
| `reasoning` | policy match, drafts | `deepseek-v4-pro` (proposed) |
| `extract` | fast JSON extraction | `deepseek-v4.1-flash` (proposed) |
| `vision` | scanned PDFs, letters | to be chosen, **not Claude** |
| `computer` | payer portal screens | to be chosen, **not Claude** |

## Neon Postgres · working

- Connection string in `DATABASE_URL`. Verified: PostgreSQL 18.
- Holds app tables, audit events and LangGraph checkpoints.

## HAPI FHIR public test server · working

- Base URL in `HAPI_FHIR_BASE` (default `https://hapi.fhir.org/baseR4`). No auth.
- Seed: `cd api && .venv/bin/python -m scripts.seed_hapi`. Six patients from `api/scripts/demo_patients.py`, each with Patient, Coverage, Condition, ServiceRequest (CPT + ICD-10) and clinical notes (DocumentReference, base64 text).
- All seeded resources carry tag `urn:preclear:demo|preclear-demo` and identifier system `urn:preclear:demo:id`. Conditional create makes the seed safe to re-run.
- HAPI purges data from time to time. If a scan finds no demo patients, re-run the seed. Backup: Medplum free tier.

## Mock payers · built (D-022, D-025)

- **PAS mock** in FastAPI: `/mock/pas/{payer}/Claim/$submit` and `$followup`, returns Da Vinci PAS `ClaimResponse` with X12 306 review action codes (A1, A3, A4).
- **Payer portal** in FastAPI at `/portal/northwind`: fictional Northwind Health provider portal with sign in, new request form and decision page. Test login from config. Used by the browser agent (Playwright). Later ideas: TOTP login, session timeout, layout change.

## NPPES NPI registry · planned

- Public, free API to check the ordering provider's NPI.
