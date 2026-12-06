# SPEC-008 · Request, human approval, PAS submission

- **Status:** done
- **Milestone:** M4
- **Related decisions:** D-002, D-003, D-021, D-022

## Goal
For a case whose criteria are all met, the Prepare agent builds the prior auth request: a Da Vinci PAS Claim bundle, an X12 278 view and a short letter of medical necessity. A person must approve before anything is sent. After approval, the Submit agent sends the bundle to the payer's PAS endpoint (a mock in this demo) exactly once and records the payer's answer.

## Scope
In: PAS bundle and 278 builders, LLM letter, approval gate (API, review queue page, case page buttons), PAS mock payer, submit agent with idempotency, graph nodes `prepare` and `submit`, thread steps.
Out: payer portal app and browser agent (SPEC-009, waits on owner ideas). Follow-up on pended and denied (SPEC-010).

## Prepare (`api/app/request/`)
- **PAS bundle** (FHIR R4, Da Vinci PAS style): `Bundle.type=collection` with `Claim` (`use=preauthorization`, `status=active`, patient, insurer, provider, priority normal, diagnosis ICD-10 list, one item with CPT, `supportingInfo` entries that point to the evidence with its quote), `Patient`, `Organization` (insurer), `Practitioner` (requester).
- **X12 278 view**: a readable JSON summary of the same request (BHT, UM request type HS, service type, procedure, diagnoses, requester, subscriber). It is a view, not an EDI file.
- **Letter**: the `reasoning` role writes 120 to 200 words from the met criteria and their quotes only. No new facts.
- Saved on `cases.request` (JSON): bundle, x12_278, letter, payload hash, prepared time.
- Then: `stage=human_review`, `status=needs_review`, a `reviews` row (gate `submit`, decision `pending`), next action "Approve submission".

## Approval gate (D-021)
- `GET /api/reviews?decision=pending` lists open gates with case summary.
- `POST /api/cases/{id}/review {"decision": "approved" | "rejected", "reviewer", "comment"}`:
  - approved → `stage=submit`, `status=agent_working`, next action "Submit to payer".
  - rejected → `stage=prepare`, `status=needs_review`, next action "Edit request" (comment kept).
- The gate lives in the database, not in LangGraph memory. The graph ends at `human_review` and the next run starts at `submit` (D-021).
- Audit `review.decided` with actor = reviewer.

## PAS mock payer (`api/app/mock_payer/`, D-022)
- `POST /mock/pas/{payer}/Claim/$submit` accepts the bundle, checks it has a Claim with `use=preauthorization`, and returns a `ClaimResponse` with `outcome=complete`, a `preAuthRef` and the X12 review action code:
  - Lakeshore HMO 74160 → **A1 certified** (approved).
  - Summit Choice 73721 → **A4 pended**, "Additional information requested: weight-bearing X-ray report".
  - Lakeshore HMO 62323 → **A3 not certified**, "Conservative therapy duration not documented".
  - Anything else → A4 pended, "Under clinical review".
- Mounted in the same FastAPI app for the demo. Labelled as a mock everywhere in the UI.

## Submit
- Idempotency key = `case_id` + payload hash. A second submit with the same key does not call the payer again.
- Writes `submissions` (channel `pas`, external id, receipt ref) and `payer_responses` (status, review action code, reason).
- A1 → `stage=closed`, `status=approved`. A4 → `stage=follow_up`, `status=payer_pended`. A3 → `stage=follow_up`, `status=denied`.
- Audit `submission.sent` and `payer.responded`.

## Acceptance criteria
- [x] Unit tests: bundle has Claim use=preauthorization with CPT, ICD-10 and supportingInfo; 278 view fields; mock payer outcomes; idempotency key stable.
- [x] Live: AUTH-1004 (CT) approved, AUTH-1006 (knee MRI) pended, AUTH-1007 (epidural) denied, each after a human approval.
- [x] Re-submitting does not create a second submission.
- [x] UI: Request panel (bundle, 278, letter), Approve / Reject on the case page, Review queue page, thread shows prepare, approval and submit steps.

## Verification
- 2026-12-06 unit: builders 3, PAS mock 6, submit keys 3, thread 1 new, graph router updated. Full unit suite 63 passed.
- Live: prepare agent read Patient, Coverage and ServiceRequest from HAPI (real member id LKS-220871 for Derrick), built the PAS bundle and 278, and `deepseek-v4-pro` wrote the letter from met criteria only.
- Gate: approving a case with no open gate returns 409. After "Sara Khan" approved AUTH-1004, 1006, 1007, one graph run each submitted to the PAS mock:
  - AUTH-1004 CT → **A1 Certified**, case closed / approved.
  - AUTH-1006 knee MRI → **A4 Pended** ("weight-bearing X-ray report"), follow up.
  - AUTH-1007 epidural → **A3 Not certified** ("conservative therapy duration not documented"), follow up.
- A second run on each case sends nothing; the database has exactly 3 submissions.
- Browser: payer response card, request panel (letter, 278, PAS bundle), human decision in the thread, review queue page.
