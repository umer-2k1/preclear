# Product

**One sentence:** Preclear gets the payer's "yes" before the patient arrives. A team of AI agents reads the order in Epic, checks eligibility, matches the chart against the payer's policy, prepares the request, waits for human approval, submits through the payer API or portal, and follows the case to a decision.

See every screen in [../design/ui-mockup.html](../design/ui-mockup.html).

## End-to-end workflow

| # | Stage | Agent | Output |
|---|---|---|---|
| 1 | Order detected | Intake | Case created from an Epic `ServiceRequest`. No duplicates. |
| 2 | Eligibility | Coverage | Live X12 270/271 via Stedi. Active? PA required? Unknown stays unknown. |
| 3 | Evidence | Evidence | Facts from FHIR resources and notes, each with a source reference. |
| 3b | Scanned docs | Vision | Facts from scanned PDFs (outside notes, payer letters). |
| 4 | Policy match | Policy | Each payer criterion: met / not met / unknown, with the source sentence. Gaps become tasks. |
| 5 | Prepare | Preparation | Da Vinci PAS bundle + X12 278 + portal form values. Validation checks. |
| 6 | Human review | (human) | Approve, edit or reject. LangGraph pauses here. |
| 7 | Submit | Execution | PAS API if the payer has one, else the browser agent on the payer portal. |
| 8 | Verify | Execution | Confirmation number, screenshot, receipt. |
| 9 | Follow-up | Follow-up | Scheduled status checks, requests for information, decision. |
| 10 | Decision | Follow-up | Approved: write back to Epic. Denied: draft appeal for human review. |

Rules: submission is not approval. A case is "approved" only when the payer response says so.

## Screens (from the mockup)

1. **Product tour:** feature overview.
2. **Dashboard:** KPIs, case table with progress, live agent activity, submission channels.
3. **Case detail:** stepper, agent thread (assistant-ui style: reasoning, tool calls, handoffs, approval gate, composer), artifact panel (Criteria, Evidence, Request, Portal).
4. **Review queue:** approvals for submit, appeal, info reply, conflicts, unknown coverage.
5. **Browser sessions:** live portal view with cursor overlay, action log, screenshot filmstrip, take over / stop.
6. **Payer follow-up:** timelines for pended → info request → approved, and denied → appeal.
7. **Workflow graph:** LangGraph nodes with current state.
8. **Audit replay:** scrubber, event log, snapshot, model, tokens, cost per step.
9. **Integrations:** health of every connection, labelled sandbox / test / mock.

## Wow moments (priority order)

1. Browser agent drives a payer portal live, with the author's cursor overlay.
2. Policy criteria linked to highlighted source sentences.
3. The "messy day": pended, request for info, denial, appeal, and a "no auth needed" auto-close.
4. Vision agent closes a gap from a scanned PDF.
5. Audit replay with screenshots and cost per step.
6. Public replay link a founder can open.

## Demo scenarios (seed data)

| Case | Service | Story |
|---|---|---|
| AUTH-1001 | MRI lumbar (72148) | Gap found (PT weeks), closed by scanned PDF, approval, portal submit |
| AUTH-1002 | CT abdomen (74160) | Clean PAS API path |
| AUTH-1003 | PT 12 visits (97110) | Missing records, task to clinic |
| AUTH-1004 | MRI knee (73721) | Pended → info request → approved |
| AUTH-1005 | Epidural (62323) | Denied → appeal draft |
| AUTH-1006 | X-ray lumbar (72100) | No auth needed → auto-close |
