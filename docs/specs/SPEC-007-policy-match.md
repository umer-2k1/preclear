# SPEC-007 · Policy match: payer criteria against the evidence

- **Status:** done
- **Milestone:** M3
- **Related decisions:** D-003, D-017, D-020

## Goal
The Policy agent loads the payer's medical policy for the ordered service. It checks each criterion against the saved evidence: **met**, **not met** or **unknown**, with the evidence that supports the result. Gaps become tasks. A case with all criteria met moves on to request preparation.

## Policies (`api/app/policy/policies.py`)
Fictional payers need fictional policies (D-003). Each policy has an ID, a title and 2 to 4 criteria, written in the style of real imaging and therapy policies. The UI labels them "Demo policy".

| Payer | CPT | Policy | Criteria (short) |
|---|---|---|---|
| Northwind Health | 72148 | NWH-IMG-014 | radiculopathy or neuro deficit; 6+ weeks conservative therapy; neuro exam documented; red flags assessed |
| Northwind Health | 97110 | NWH-PT-022 | diagnosis supports therapy; PT initial evaluation with functional goals; 12 visits or fewer |
| Northwind Health | 62323 | NWH-PAIN-007 | radicular pain; imaging shows nerve root involvement; level and approach specified |
| Summit Choice | 73721 | SCH-MSK-009 | mechanical symptoms or positive meniscal test; 6+ weeks conservative therapy; weight-bearing X-ray done |
| Lakeshore HMO | 74160 | LKS-IMG-031 | abdominal pain 2+ weeks or with fever or weight loss; prior imaging or labs nondiagnostic |
| Lakeshore HMO | 62323 | LKS-PAIN-012 | radicular pain; imaging shows nerve root involvement; level and approach specified |

No policy for the pair → case goes to human review (gate `conflict`, "No policy on file").

## Matching
1. The LLM `reasoning` role gets the criteria and the evidence list (id, label, value, quote). It returns JSON: per criterion `result`, `evidence_ids`, `rationale`.
2. **Guards** (code, not the model):
   - Unknown criterion IDs are ignored. A criterion the model skipped is `unknown`.
   - Evidence IDs not in the case are removed.
   - `met` with no valid evidence ID becomes `unknown` ("no source").
3. Results are saved as `requirements` rows (policy_id, text, result, evidence_ids, rationale).

## Outcome
- All met → `stage=prepare`, `status=agent_working`, next action "Prepare request".
- Any not met or unknown → `status=missing_records`, one `tasks` row per gap ("Find documentation: <criterion>"), next action "Close documentation gaps".
- LLM fails → all criteria `unknown`, same as a gap. Never guessed.
- Audit `policy.matched` (policy id, counts, agent run id). Actor `policy_agent`.

## Graph
New node `policy_match`. Edges: evidence → policy_match → END.

## Acceptance criteria
- [x] Unit tests: policy lookup, guards (bad ids, met without evidence, skipped criteria), outcome rules.
- [x] Live: the 5 PA cases get criteria. Maria (MRI) shows the PT weeks gap. Aisha (PT) shows the missing PT evaluation. Derrick (CT) is all met.
- [x] Case page shows the criteria checklist with results, rationale and linked evidence quotes. Thread shows the policy step.

## Verification
- 2026-12-06 unit: `test_policies.py` 4, `test_policy_match.py` 4, policy step in `test_thread.py` 1, router update in `test_workflow_graph.py`. Full unit suite 50 passed.
- Live, model `deepseek-v4-pro` (role `reasoning`), after a demo reset (case numbers now AUTH-1001 to 1008):
  - AUTH-1003 Maria, MRI (NWH-IMG-014): 3 met, `conservative_6w` **not met** ("only 4 weeks of physical therapy"). Status missing records, 1 clinic task.
  - AUTH-1004 Derrick, CT (LKS-IMG-031): 2/2 met → `stage=prepare`.
  - AUTH-1005 Aisha, PT (NWH-PT-022): `pt_evaluation` **unknown** (no PT initial evaluation in the chart). Status missing records, 1 clinic task.
  - AUTH-1006 James, knee MRI (SCH-MSK-009): 3/3 met → prepare.
  - AUTH-1007 Linda, epidural (LKS-PAIN-012): 3/3 met → prepare (the denial comes from the payer later, SPEC-009).
  - Every "met" result cites evidence ids that exist on the case.
- Graph runs for AUTH-1003 and AUTH-1005 streamed `node_started policy_match` → `node_finished` → `run_finished`.
- Browser: case page shows the "Payer criteria" checklist with results, rationale and quoted evidence, the "Open tasks" panel, and the Policy agent step in the thread.
- Fixed: the thread panel showed "No agent steps yet" while loading; now it shows a loading state.
