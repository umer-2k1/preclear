# SPEC-005 · Evidence: chart facts with a source on each

- **Status:** done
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
- [x] Unit tests: condition and order facts, note decoding, quote check (kept, dropped, spacing).
- [x] Unit test: LLM JSON parse handles code fences and bad JSON.
- [x] Live: running on the 5 demo cases saves facts with quotes; every note fact quote is in its note.
- [x] Case detail page shows coverage, evidence (with source and quote) and the audit timeline.

## Verification
- 2026-12-06 unit: 12 new tests (`test_evidence_facts.py` 3, `test_evidence_notes.py` 4, `test_evidence_extract.py` 4, plus spacing case). Full unit suite 36 passed.
- Live: `tests/test_evidence_live.py` 1 passed. Every saved note quote was found again in its HAPI note.
- `POST /api/evidence/run` on the 5 PA-required cases, model `deepseek-v4.1-flash` (role `extract`):
  - AUTH-1007 Maria: 3 FHIR + 11 note facts (2 notes). AUTH-1008: 3 + 4. AUTH-1009: 3 + 3. AUTH-1010: 3 + 6 (2 notes). AUTH-1011: 3 + 2.
  - 0 facts dropped by the quote check. 0 LLM errors. All 5 cases → `stage=policy_match`.
- Each run wrote an `agent_runs` row and `tool_calls` rows (3 FHIR reads + 1 LLM call per note).
- OpenCode Go needs an `x-opencode-session` header (D-018). We send `preclear-<case>-<node>`.
- Browser: `/cases/AUTH-1007` shows the evidence list with quotes and sources, the coverage card and the audit trail.
