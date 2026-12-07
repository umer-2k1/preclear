# SPEC-014 · Plain-language UI and agent cards

- **Status:** done
- **Milestone:** M6
- **Owner:** agent
- **Related decisions:** D-019, D-027

## Goal
A founder who does not know healthcare codes or EHR systems can watch a case and understand what each agent did, with no clicks and no raw data. The owner said the screens were full of jargon and the tool calls showed JSON.

## Scope
In: a plain title, summary and tone for each agent step; agent cards with the real result (insurance status, quotes, rule checklist, portal screenshots, booking); a step tracker in plain words; plain meanings next to every code; plain status labels; a simpler dashboard. The raw tool calls stay behind a "Technical details" link.
Out: a separate presenter view.

## Behavior
- The thread API adds `card: {kind, agent, title, summary, tone}` to each message. Built from saved records only, as before (D-019). No new model call.
- Case page:
  - Header: patient, test and reason in plain words, each code as a small chip with a tooltip that says what kind of code it is.
  - Step tracker: Order, Insurance, Chart, Rules, Request, You, Sent, Decision, Booked. The current step is highlighted. While a run is live, the current agent shows a sentence of what it does now.
  - One card per step: icon, plain title, plain summary, a tone (green, amber, red, gray) and the result:
    - chart: up to 3 quotes, each with its note;
    - rules: the checklist with ticks and crosses (latest run);
    - portal: the screenshot replay;
    - booking: date and time.
  - "Technical details" on each card opens the old view (reasoning, tool calls, JSON, model and tokens).
- Status words: plain labels, for example "Waiting for your approval", "Approved by insurer", "Insurer asked for more info".
- Dashboard: 4 numbers (Needs your approval, Agents working, Approved, Missing records), cases as plain rows.

## Acceptance criteria
- [x] Unit tests: a card for each audit action, tone by outcome, no codes like A1 in the title or summary.
- [x] Case page shows no JSON until "Technical details" is opened.
- [x] Every ICD-10 and CPT code on the case page has a plain meaning next to it.
- [x] Checked in the browser at 1280 and 1024 px.

## Verification
2026-12-07:
- `test_plain_cards.py` passes (cards for each action, tones, no codes in titles). 103 unit tests pass. `tsc` passes.
- Live run: reset, charts only, order signed for Maria (72148). The Rules agent card showed 3 of 4 rules met. The 6-week therapy rule showed red, with a plain reason next to the chart quotes.
- Browser check at 1280 and 1024 px on Dashboard, Cases, Needs your approval, Insurer answers, Tour and the case page: no sideways scroll, no JSON on the page until "Technical details" is opened.
- Dashboard shows four plain numbers. Status words, menu names, the activity feed and the tour use plain words. Codes show as chips with a tooltip next to their meaning.

