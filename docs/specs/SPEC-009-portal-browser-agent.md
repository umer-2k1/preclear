# SPEC-009 · Payer portal and browser agent

- **Status:** done
- **Milestone:** M4
- **Owner:** agent
- **Related decisions:** D-003, D-011, D-021, D-025

## Goal
Some payers have no prior auth API. For them, the Submit agent opens the payer's provider portal in a browser, fills the request like a person, and reads the decision. A reviewer can replay every step with screenshots.

## Scope
In: a fictional payer portal (Northwind Health), a Playwright browser agent, channel choice by payer, `browser_sessions` with screenshots, replay UI on the case page and on `/browser`.
Out: a vision or computer-use model (D-025), portal follow-ups (replies and appeals still go through PAS), real payer portals.

## Behavior
1. A person approves the submit gate (D-021). The Submit agent reserves the submission row with the idempotency key, as for PAS.
2. `channel_for(payer)`: Northwind Health → `portal`, all others → `pas`.
3. Portal channel: a `browser_sessions` row is created. The agent:
   - opens `/portal/northwind/login`, types the User ID and Password (stored as "••••••"), clicks "Sign in";
   - clicks "New prior authorization";
   - fills Member ID, date of birth, patient name, CPT, ICD-10, ordering NPI and a clinical summary (the approved letter, cut at 1,500 characters on a word);
   - clicks "Submit request" and reads the reference and decision (`#ref`, `#decision[data-code]`).
   Each step moves a drawn cursor to the element and saves a screenshot.
4. The decision maps to the same X12 306 codes as PAS (A1, A3, A4). The case moves the same way. The portal gives the same reference for the same form, so a retry does not create a second request.
5. Errors (sign in fails, the portal refuses the form, a timeout) end the session with `status=error`, mark the submission `error`, and set the case to `needs_review`.
6. Audit: `browser.session` (with `screenshot_ref` of the last step), `submission.sent` with `channel=portal`, `payer.responded`.

## Interfaces
- Portal: `GET/POST /portal/northwind/login`, `GET /portal/northwind/`, `GET/POST /portal/northwind/auth/new`, `GET /portal/northwind/auth/{ref}`
- `GET /api/browser-sessions[?case_id=]`, `GET /api/screenshots/{session}/{NN}.png`
- Code: `app/portal/`, `app/browser/form.py` (`portal_form`), `app/browser/agent.py` (`submit_on_portal`), `app/request/submit.py` (`channel_for`, `_via_portal`)
- Web: `/browser` page, "Payer portal session" panel on the case page, tool card `portal.submit`

## Acceptance criteria
- [x] Unit tests: portal sign in guard, submit and decision, same reference on resubmit, missing field; portal form values; channel by payer.
- [x] Live: AUTH-1003 approved → browser agent on the portal → A1 → closed / approved, one submission row.
- [x] Screenshots show the agent cursor; the password never appears in stored steps.
- [x] UI: replay player with step list on `/browser` and on the case page.

## Verification
2026-12-06. 81 unit tests pass. AUTH-1003 (Maria Alvarez, lumbar MRI, Northwind Health): Sara Khan approved the submit gate. The browser agent ran 14 steps in about 16 s (open, sign in, new request, 7 fields, submit, read). Portal reference NWH-B2B3DAEA, decision A1 "Certified in total". Case closed / approved. Session 1 has 14 screenshots, served at `/api/screenshots/1/NN.png`. Checked in the browser: `/browser` and the case page panel play the run step by step.
