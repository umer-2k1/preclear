# SPEC-005 · Evidence: chart facts with a source on each

- **Status:** in progress
- **Milestone:** M2
- **Related decisions:** D-009, D-016

## Goal
The Evidence agent reads the patient's chart for a case that needs prior auth. It saves clinical facts as `evidence_items`. Every fact has a source (FHIR reference) and, for facts from notes, an exact quote. The case detail page shows the facts.

## Scope
In: structured facts from FHIR (diagnoses, the order), text notes from `DocumentReference`, LLM extraction (role `extract`), quote check, agent run and tool call records, evidence API, case detail page.
Out: scanned PDFs and the `vision` role (later, model not chosen). Policy match (SPEC-007). LangGraph (SPEC-006).

## Behavior
1. `POST /api/cases/{id}/evidence` runs the agent on one case. `POST /api/evidence/run` runs it on every case in `stage=evidence, status=agent_working`.
2. The agent reads from the case's FHIR source (`source_order_ref` prefix):
   - `Condition?patient=` → one fact per active diagnosis. Label "Diagnosis", value `ICD-10 code + text`, `source_type=fhir`, confidence 1.
   - The `ServiceRequest` → one fact "Ordered service" (CPT + text) and one "Ordering provider". Order notes are **not** evidence (seed notes describe the demo scenario).
   - `DocumentReference?patient=` with `text/plain` attachments → notes.
3. For each note, the LLM `extract` role returns JSON facts: `label`, `value`, `quote`. Labels come from a fixed list: Symptom duration, Pain severity, Exam finding, Conservative therapy, Medication, Imaging, Red flags, Functional limitation, Plan.
4. **Quote check:** a fact is kept only if its quote appears in the note text (case and spaces ignored). Dropped facts are counted in the audit. This stops made-up facts.
5. Saved notes facts use `source_type=document`, `source_ref=<source>:DocumentReference/<id>`, the quote, and confidence 0.9.
6. Each LLM call writes an `agent_runs` row (node `evidence`, role, model, tokens, latency) and a `tool_calls` row per FHIR read.
7. Result:
   - At least one note → `stage=policy_match`, `status=agent_working`, next action "Match payer policy".
   - No notes → `status=missing_records`, a `tasks` row "Request clinical notes from clinic", next action "Get clinical notes".
8. Audit: `evidence.collected` with counts (fhir facts, note facts, dropped). Actor `evidence_agent`.
9. Idempotent: runs only on cases in `stage=evidence, status=agent_working`.
10. The LLM is down or returns bad JSON → that note gives no facts and the audit says so. The case still moves on with FHIR facts. Unknown stays unknown.

## Acceptance criteria
- [ ] Unit tests: condition and order facts, note decoding, quote check (kept, dropped, spacing).
- [ ] Unit test: LLM JSON parse handles code fences and bad JSON.
- [ ] Live: running on the 5 demo cases saves facts with quotes; every note fact quote is in its note.
- [ ] Case detail page shows coverage, evidence (with source and quote) and the audit timeline.

## Verification
(filled when done)
