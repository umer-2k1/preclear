# SPEC-010 · Follow-up: records, info requests, denials and appeals

- **Status:** in progress
- **Milestone:** M5
- **Related decisions:** D-021, D-022, D-023

## Goal
After a gap or a payer answer, the case keeps moving. Staff can add an outside record; the agents read it and re-check the policy. A pended case gets a reply with the requested information. A denied case gets an appeal. Every reply and appeal waits for human approval, and is sent once.

## Add a record (gap closure)
- `POST /api/cases/{id}/documents {"title", "text"}` saves the text in `case_documents` and runs the extract model on it (same prompt and quote check as SPEC-005). Facts are saved with `source_ref=upload:CaseDocument/<id>`.
- Scanned PDFs need the `vision` role; until a vision model is chosen, staff paste or upload the text (D-023).
- Case in `missing_records` → its gap tasks are closed, old criteria results are replaced, `stage=policy_match, status=agent_working`. The next run re-checks the policy and continues to prepare.
- Case in `follow_up` → the new facts are used by the Follow-up agent.
- Audit `document.added` (actor = staff) and `evidence.collected`.

## Follow-up agent (graph node `follow_up`)
Runs when `stage=follow_up` and status is `payer_pended` or `denied`.
1. Reads the payer's reason (latest `payer_responses` row) and the case evidence.
2. The `reasoning` role returns JSON: `addressed` (does the evidence answer the reason?), `evidence_ids`, `letter` (reply or appeal, from evidence only). Code drops unknown ids; `addressed` with no ids becomes false.
3. Not addressed → `status=missing_records`, task "Get records for payer: <reason>". Adding a record moves it back to `follow_up / agent_working`.
4. Addressed → saves `request.followup = {kind: info_reply | appeal, reason, letter, evidence_ids, sent: false}`, opens a review gate (`info_reply` or `appeal`), `status=needs_review`.

## Approval and send
- The gate accepts `submit`, `info_reply` and `appeal`. Approved → `stage=submit, status=agent_working`.
- The Submit agent sends an unsent follow-up to the mock payer `POST /mock/pas/{payer}/Claim/$followup` with the auth ref, kind, letter and cited evidence. Idempotency key = case + follow-up hash.
- Mock rules (D-022): `info_reply` → **A1**. `appeal` → **A1** (overturned) if an attachment is labelled "Conservative therapy", else **A3** (upheld).
- A1 → closed / approved. A3 after appeal → closed / denied.

## Acceptance criteria
- [x] Unit tests: follow-up guards, mock follow-up rules, gate accepts the three kinds.
- [x] Live: AUTH-1006 (pended for X-ray) → reply drafted from the radiology report → approved → A1.
- [x] Live: AUTH-1007 (denied) → no conservative therapy evidence → task; staff adds an outside PT note → appeal → approved → A1 overturned.
- [x] Live: AUTH-1003 (PT weeks gap) → staff adds outside PT note for weeks 5 and 6 → criteria all met → prepare → approval gate.
- [x] UI: "Add record" on the case page, follow-up letter in the request panel, approval bar for reply and appeal, Follow-up page lists pended and denied cases.

## Verification
2026-12-06, live on Neon, Epic sandbox, mock PAS and OpenCode Go.
- Unit tests: 67 pass (`pytest -m "not live"`), including `test_followup_draft` and `test_mock_pas`.
- AUTH-1006 James: A4 pended for an X-ray report. The agent drafted a reply that cites the radiology report. Approved by Sara Khan. Mock payer answered A1. Closed / approved.
- AUTH-1007 Linda: A3 denied. The agent found no conservative therapy evidence and set `missing_records` with a task. Staff added an outside PT discharge note. The agent drafted an appeal. Approved. Mock payer answered A1 "Appeal overturned". Closed / approved.
- AUTH-1003 Maria: gap "only 4 weeks PT". Staff added an outside PT note for weeks 5 and 6. Criteria 4/4 met. Prepare ran. The case waits at the submit approval gate.
- 5 submissions in total, one row for each send. No duplicates.
- UI checked in the browser: Add record form, follow-up tab in the request panel, approval bar for reply and appeal, `/follow-up` page lists all 5 payer answers.
