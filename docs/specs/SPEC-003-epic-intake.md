# SPEC-003 · Intake: EHR order to case

- **Status:** in progress
- **Milestone:** M1
- **Related decisions:** D-002, D-016

## Goal
The Intake agent reads new orders from the EHR and creates one case per order. The Dashboard and Cases pages show real cases.

## Findings that shape this spec (2026-12-06)
- The Epic sandbox has real `ServiceRequest` orders (chest X-rays, labs, a cast application), but **no MRI orders** and **no Coverage** for its test patients. Our backend app cannot write to Epic.
- So intake reads from **two FHIR R4 sources** with the same code (decision D-016):
  - `epic`: Epic sandbox, real orders, JWT auth.
  - `hapi`: public HAPI FHIR test server, our seeded demo patients (MRI and other prior auth scenarios). No auth. Tagged so we only read our own data.

## Scope
In: FHIR source adapters, order mapping, intake service, HAPI seed script, cases and intake API, Dashboard and Cases pages on real data.
Out: eligibility (SPEC-004), evidence (SPEC-005), LangGraph (SPEC-006). Intake runs as a plain service now; it becomes the first graph node in SPEC-006.

## Behavior
1. `POST /api/intake/scan {"source": "epic" | "hapi"}` scans the known patients of that source for orders.
2. For each `ServiceRequest`:
   - Status not in `active`, `on-hold`, `draft` → **skip** ("order not open").
   - Category is laboratory → **skip** ("lab order, prior auth not applicable").
   - `source_order_ref` = `<source>:ServiceRequest/<id>`. Already exists → **duplicate**, no new case.
   - Else **create** a case: service code (CPT if present, else the order text), display, diagnosis codes from `reasonCode`, patient reference and name, payer from `Coverage` (or `null` = unknown, never guessed), `stage=coverage`, `status=agent_working`, `next_action="Check eligibility"`.
   - Write an `audit_events` row `intake.case_created` with the FHIR reference.
3. The scan returns one result per order: created / duplicate / skipped, with the reason.
4. `GET /api/cases` lists cases, newest first. `GET /api/cases/{id}` returns one case with its evidence and audit events.
5. Seed: `python -m scripts.seed_hapi` creates the demo patients from `docs/product.md` on HAPI with conditional create (safe to re-run). HAPI purges data; re-run the seed when needed.

## Acceptance criteria
- [ ] Mapping unit tests: CPT extraction, lab skip, closed-order skip, missing coverage → payer `null`.
- [ ] Scanning Epic twice creates cases once (second scan: all duplicate or skipped).
- [ ] HAPI seed creates 6 demo orders; scanning HAPI creates 6 cases with CPT codes and payers.
- [ ] Every created case has an `intake.case_created` audit event.
- [ ] Dashboard shows KPIs and the case table from the API. "Import orders" runs both scans and shows the result.
- [ ] Cases page lists all cases.

## Verification
To be filled when done.
