# Data model

Status: draft. Finalized in spec SPEC-002.

Store references to EHR resources, not copies of whole charts.

| Table | Purpose | Key fields |
|---|---|---|
| `cases` | One prior auth case | id (AUTH-1001), source_order_ref, patient_ref, service_code, diagnosis_codes, payer, stage, status, next_action, created_at |
| `evidence_items` | One fact with its source | case_id, label, value, source_type (fhir / document / human), source_ref, quote, retrieved_at, confidence |
| `requirements` | One payer criterion | case_id, policy_id, text, result (met / not_met / unknown), evidence_ids |
| `tasks` | Gaps and follow-ups | case_id, kind, owner, status, due_at |
| `reviews` | Human decisions | case_id, gate (submit / appeal / info_reply / conflict), decision, reviewer, comment, decided_at |
| `submissions` | Each external send | case_id, channel (pas / portal), idempotency_key, external_id, payload_hash, status, receipt_ref |
| `payer_responses` | Each payer answer | submission_id, status, review_action_code, reason, raw_ref, received_at |
| `agent_runs` | One node execution | case_id, node, model_role, model, tokens_in, tokens_out, cost, latency_ms, started_at, ended_at |
| `tool_calls` | One tool call | agent_run_id, tool, input, output, status, latency_ms |
| `audit_events` | Append-only event log | case_id, actor, action, detail, screenshot_ref, created_at |
| `browser_sessions` | Browser agent runs | case_id, portal, steps, status, screenshots |

LangGraph checkpoints use the official Postgres checkpointer tables. `thread_id` = case ID.

## Status values

`stage`: intake, coverage, evidence, policy_match, prepare, human_review, submit, follow_up, closed.

`status` (shown in UI): agent_working, needs_review, missing_records, submitted, payer_pended, approved, denied, no_auth_needed, closed.

Rules: unknown is never stored as false. Pending is never shown as approved.
