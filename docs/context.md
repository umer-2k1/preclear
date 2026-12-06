# Context

## The problem

In US healthcare, many services (MRI, CT, injections, therapy) need **prior authorization**: the insurer (payer) must approve the service before the provider performs it.

Today, clinic staff do this by hand:

1. Check the patient's insurance and whether the service needs prior auth.
2. Find the payer's policy criteria.
3. Search the chart (EHR) for evidence that meets each criterion.
4. Fill the payer's form, on a portal, by fax or through an API.
5. Wait days. Answer requests for more information. Handle denials and appeals.

This work is slow, repetitive and error-prone. It delays patient care.

## The goal

Build **Preclear**, an AI agent system that does this work from the EHR order to the payer decision, with a human approval gate before anything is sent.

**Purpose of this build:** a portfolio demo that impresses healthcare startup founders and gets the author hired or contracted. It is **not** a product for sale.

So the priorities are:

1. **Realism.** Use real systems and real standards wherever a demo can reach them.
2. **Visible agent work.** Every step, reasoning block, tool call and artifact is shown in the UI.
3. **Wow moments.** Live browser agent with a visible cursor, sourced policy matching, the "messy day" timeline.
4. **Professional quality.** Production-grade UI and code structure, not a script with a UI on top.

## Users (personas in the demo)

| User | Needs |
|---|---|
| Authorization specialist | Case queue, prepared request, next action |
| Clinical reviewer | Evidence with sources, gaps |
| Operations manager | Workload, ageing, exceptions, cost |
| Compliance reviewer | Audit trail of every agent action and approval |

## Constraints

- **Synthetic data only.** No real patient data anywhere.
- **No compliance work.** HIPAA, BAAs, multi-tenancy and PHI redaction are out of scope (decision D-004).
- **Free services only.** Every external service must have a free tier or sandbox.
- **Fictional payers.** Payer portals and brands are invented (Northwind Health, Summit Choice, Lakeshore HMO). Never copy a real insurer's portal or brand.
- **Honest labels.** Every integration is labelled sandbox, test or mock in the UI.
- **Human approval** before any external submission, appeal or case close.

## Out of scope

- Real payer connections, production Epic, real PHI.
- Claims (837) and billing.
- Medical decision-making. The agent never decides what is clinically right.
