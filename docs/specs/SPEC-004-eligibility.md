# SPEC-004 · Coverage: Stedi eligibility and "PA required?"

- **Status:** in progress
- **Milestone:** M2
- **Related decisions:** D-005, D-016, D-017

## Goal
The Coverage agent sends a real X12 270 eligibility check to Stedi for each new case. It reads the 271. It then decides: prior auth **required**, **not required**, or **unknown**. Unknown is never stored as "no".

## Findings that shape this spec (2026-12-06)
- Stedi test keys accept only fixed **mock members** and service type code `30`. The NPI must pass the check digit (`1999999984` does).
- The endpoint `POST /2024-04-01/change/medicalnetwork/eligibility/v3` works with the mocks. The newer `2026-06-01/eligibility-check` endpoint rejects them ("Member is not in the model").
- The mock 271s return active coverage, plan names and many benefits. They do **not** return a usable `authOrCertIndicator` for imaging. Ambetter returns free text such as "Prior authorization may be required".
- So the 271 answers "is the patient covered?". The "PA required?" answer comes from a **payer rule table** (decision D-017). Each rule has a source label. Free-text PA hints from the 271 are kept as evidence.

## Payer to mock member map
Our payers are fictional (D-005). Each maps to one Stedi mock member:

| Our payer | Stedi mock | Trading partner | Member |
|---|---|---|---|
| Northwind Health | Humana | 61101 | HUMANA123, Jane Doe, 1975-05-05 |
| Summit Choice | Aetna | 60054 | AETNA12345, Jane Doe, 2004-04-04 |
| Lakeshore HMO | Ambetter | 68069 | AMBETTER123, John Doe, 1994-04-04 |

The request carries the mock member, not our demo patient. The UI says so ("Stedi test member").

## PA rule table (demo policy, `api/app/coverage/rules.py`)

| Payer | CPT | PA |
|---|---|---|
| Northwind Health | 72148, 97110, 62323 | required |
| Northwind Health | 72100 | not required |
| Summit Choice | 73721 | required |
| Lakeshore HMO | 74160, 62323 | required |

Any pair not in the table → **unknown**.

## Behavior
1. `POST /api/cases/{id}/coverage` runs the Coverage agent on one case. `POST /api/coverage/run` runs it on every case in `stage=coverage, status=agent_working`.
2. Payer is `null` → no 270. Decision **unknown** ("payer unknown").
3. Payer has no mock → no 270. Decision **unknown** ("payer not connected").
4. Else send the 270. Stedi error → decision **unknown** with the error. Parse the 271:
   - Coverage inactive → **unknown** ("coverage inactive").
   - Active → look up the rule table: required / not required / unknown.
5. Apply the decision to the case:
   - **required** → `stage=evidence`, `status=agent_working`, next action "Gather clinical evidence".
   - **not required** → `stage=closed`, `status=no_auth_needed`, next action none.
   - **unknown** → `stage=coverage`, `status=needs_review`, open `reviews` row with gate `coverage_unknown`, next action "Confirm coverage".
6. Save a coverage summary on the case (`cases.coverage` JSON): decision, reason, rule source, plan, active, payer, member, PA hints, Stedi control number, checked time.
7. Audit: `coverage.eligibility_checked` (with the 271 summary) and `coverage.decided`. Actor `coverage_agent`.
8. Running again on a case that is past `coverage` does nothing (idempotent).

## Acceptance criteria
- [ ] 271 parser unit tests: active, inactive, plan name, PA hints, errors.
- [ ] Decision unit tests: required, not required, unknown (no payer, unmapped payer, CPT not in table, inactive).
- [ ] Live test: one real Stedi call for the Northwind mock returns active coverage.
- [ ] X-ray case (72100) closes as `no_auth_needed`. Epic cases go to `needs_review` with a `coverage_unknown` review.
- [ ] Case API returns the coverage summary. The case table and dashboard show it.

## Verification
(filled when done)
