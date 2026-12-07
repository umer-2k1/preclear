"""Build the agent thread from saved records (SPEC-006, D-019). Pure functions.

One assistant message per agent step. Parts follow assistant-ui's ThreadMessageLike:
reasoning, tool-call (toolCallId, toolName, args, result) and text.
"""

from typing import Any

from app.workflow.plain import card

Part = dict[str, Any]
Msg = dict[str, Any]

AGENT_NAME = {
    "intake_agent": "Intake agent",
    "coverage_agent": "Coverage agent",
    "evidence_agent": "Evidence agent",
    "policy_agent": "Policy agent",
    "prepare_agent": "Prepare agent",
    "submit_agent": "Submit agent",
    "followup_agent": "Follow-up agent",
    "scheduling_agent": "Scheduling agent",
}


def _tool(call_id: str, name: str, args: dict, result: Any) -> Part:
    return {"type": "tool-call", "toolCallId": call_id, "toolName": name, "args": args, "result": result}


def _msg(ev: dict, parts: list[Part], meta: dict | None = None, role: str = "assistant") -> Msg:
    return {
        "id": f"evt-{ev['id']}",
        "role": role,
        "agent": AGENT_NAME.get(ev["actor"], ev["actor"]),
        "created_at": ev["created_at"],
        "parts": parts,
        "meta": meta or {},
    }


def _intake(ev: dict, case: dict) -> Msg:
    d = ev["detail"]
    return _msg(ev, [
        {"type": "reasoning", "text": (
            "Rules: an order becomes a case when it is open (active, on-hold or draft) and is not a lab order. "
            f"Order {d.get('order')} is open and is not a lab order. "
            + (f"Payer from FHIR Coverage: {case['payer']}." if case.get("payer") else "No Coverage on file, so the payer stays unknown.")
        )},
        _tool(f"{ev['id']}-fhir", "fhir.read", {"source": d.get("source"), "resource": d.get("order")},
              {"service": d.get("service"), "patient": case.get("patient_name")}),
        {"type": "text", "text": f"Created case {case['id']} for {case.get('service_display') or d.get('service')}."},
    ])


def _coverage(checked: dict | None, decided: dict, case: dict) -> Msg:
    d = decided["detail"]
    parts: list[Part] = []
    elig = (checked or {}).get("detail", {}).get("eligibility") or {}
    if checked:
        c = checked["detail"]
        parts.append({"type": "reasoning", "text": (
            f"Payer {case.get('payer')} is connected through Stedi (test mode, mock member). "
            "Send an X12 270 for service type 30 and read the 271 for active coverage and plan."
        )})
        parts.append(_tool(f"{checked['id']}-stedi", "stedi.eligibility",
                           {"trading_partner": c.get("trading_partner"), "control_number": c.get("control_number"),
                            "service_type": "30"},
                           {"active": elig.get("active"), "plan": elig.get("plan"), "payer": elig.get("payer_name"),
                            "member_id": elig.get("member_id"), "pa_hints": elig.get("pa_hints") or [],
                            "error": c.get("error")}))
    else:
        parts.append({"type": "reasoning", "text": "No eligibility check possible: " + d["reason"] + "."})
    if d.get("rule_source"):
        parts.append({"type": "reasoning", "text": (
            "The 271 says the member is covered but does not say if prior auth is needed. "
            f"Look up payer + CPT {case['service_code']} in the payer rule table."
        )})
        parts.append(_tool(f"{decided['id']}-rule", "policy.rule_lookup",
                           {"payer": case.get("payer"), "cpt": case["service_code"]},
                           {"decision": d["decision"], "source": d["rule_source"]}))
    outcome = {"required": "Prior auth is required.", "not_required": "No prior auth needed. Case closed.",
               "unknown": "Unknown, sent to human review. Unknown is never treated as no."}[d["decision"]]
    parts.append({"type": "text", "text": f"{d['reason']}. {outcome}"})
    return _msg(decided, parts)


def _evidence(ev: dict, run: dict | None, calls: list[dict]) -> Msg:
    d = ev["detail"]
    source = ("the outside record staff added" if d.get("document_id")
              else "the order, active diagnoses and clinical notes from FHIR")
    parts: list[Part] = [{"type": "reasoning", "text": (
        f"Read {source}. Extract facts with the extract model. "
        "Keep a fact only if its quote is found word for word in the text."
    )}]
    for c in calls:
        out = c.get("output") or {}
        if c["tool"] == "llm.extract" and out.get("reasoning"):
            parts.append({"type": "reasoning", "text": f"Model reasoning ({c['input'].get('title')}): {out['reasoning']}"})
        result = {k: v for k, v in out.items() if k != "reasoning"}
        if c["status"] != "ok":
            result["status"] = c["status"]
        parts.append(_tool(f"tc-{c['id']}", c["tool"], c["input"], result))
    parts.append({"type": "text", "text": (
        f"Saved {d.get('fhir_facts', 0) + d.get('note_facts', 0)} facts: {d.get('fhir_facts', 0)} from FHIR, "
        f"{d.get('note_facts', 0)} quoted from {d.get('notes', 0)} notes. Dropped {d.get('dropped', 0)} ungrounded."
        + (f" Errors: {'; '.join(d['errors'])}" if d.get("errors") else "")
    )})
    meta = {}
    if run:
        meta = {k: run.get(k) for k in ("model", "tokens_in", "tokens_out", "latency_ms")}
    return _msg(ev, parts, meta)


def _policy(ev: dict, run: dict | None, calls: list[dict]) -> Msg:
    d = ev["detail"]
    if not d.get("policy_id"):
        return _msg(ev, [{"type": "reasoning", "text": "Look up the payer policy for this payer and CPT."},
                         {"type": "text", "text": "No policy on file. Sent to human review."}])
    parts: list[Part] = [{"type": "reasoning", "text": (
        "Load the payer's medical policy for this service. Check each criterion against the saved evidence only. "
        "Code rules: 'met' needs at least one cited evidence item; anything not shown stays unknown."
    )}]
    for c in calls:
        out = c.get("output") or {}
        if c["tool"] == "llm.match" and out.get("reasoning"):
            parts.append({"type": "reasoning", "text": f"Model reasoning: {out['reasoning']}"})
        parts.append(_tool(f"tc-{c['id']}", c["tool"], c["input"], {k: v for k, v in out.items() if k != "reasoning"}))
    gaps = d.get("not_met", 0) + d.get("unknown", 0)
    parts.append({"type": "text", "text": (
        f"Policy {d['policy_id']}: {d.get('met', 0)} met, {d.get('not_met', 0)} not met, {d.get('unknown', 0)} unknown. "
        + ("All criteria met. Ready to prepare the request." if not gaps else f"{gaps} gap(s) sent to the clinic as tasks.")
    )})
    meta = {k: run.get(k) for k in ("model", "tokens_in", "tokens_out", "latency_ms")} if run else {}
    return _msg(ev, parts, meta)


def _run_meta(run: dict | None) -> dict:
    return {k: run.get(k) for k in ("model", "tokens_in", "tokens_out", "latency_ms")} if run else {}


def _tool_parts(calls: list[dict]) -> list[Part]:
    parts: list[Part] = []
    for c in calls:
        out = c.get("output") or {}
        if out.get("reasoning"):
            parts.append({"type": "reasoning", "text": f"Model reasoning: {out['reasoning']}"})
        parts.append(_tool(f"tc-{c['id']}", c["tool"], c["input"], {k: v for k, v in out.items() if k != "reasoning"}))
    return parts


def _prepare(ev: dict, run: dict | None, calls: list[dict]) -> Msg:
    d = ev["detail"]
    parts: list[Part] = [{"type": "reasoning", "text": (
        "All criteria are met. Read patient, coverage and requester from FHIR. Build a Da Vinci PAS Claim bundle "
        "(use=preauthorization) with each met criterion and its quote as supportingInfo, an X12 278 view, and a "
        "letter written only from those facts. Then stop: a person must approve before anything is sent."
    )}]
    parts += _tool_parts(calls)
    parts.append({"type": "text", "text": (
        f"Request ready: PAS bundle with {d.get('supports', 0)} supporting items"
        + (", 278 view and letter." if d.get("letter") else ", 278 view (letter failed).")
        + " Waiting for human approval."
    )})
    return _msg(ev, parts, _run_meta(run))


def _review(ev: dict) -> Msg:
    d = ev["detail"]
    verb = "Approved" if d.get("decision") == "approved" else "Rejected"
    text = f"{verb} the submission." + (f" Comment: {d['comment']}" if d.get("comment") else "")
    return _msg(ev, [{"type": "text", "text": text}], role="user")


def _submit(sent: dict | None, responded: dict, run: dict | None, calls: list[dict]) -> Msg:
    d = responded["detail"]
    how = ("This payer has no PAS API, so the browser agent signs in to its provider portal, fills the form by "
           "field labels and reads the decision from the page (fictional portal in this demo)."
           if d.get("channel") == "portal" else
           "Then POST the bundle to the payer's PAS Claim/$submit endpoint (mock in this demo).")
    parts: list[Part] = [{"type": "reasoning", "text": (
        "Approved by a person. Reserve the submission with an idempotency key first, so a retry can never send "
        "twice. " + how
    )}]
    parts += _tool_parts(calls)
    outcome = {"A1": "Approved. The scheduling agent books the procedure next.", "A4": "Pended by the payer.", "A3": "Denied by the payer."}.get(d.get("review_action"), "")
    parts.append({"type": "text", "text": (
        f"Payer answered {d.get('review_action')} {d.get('display')}"
        + (f": {d['reason']}" if d.get("reason") else "") + f". Auth ref {d.get('preAuthRef')}. {outcome}"
    )})
    return _msg(sent or responded, parts, _run_meta(run))


def _followup(ev: dict, run: dict | None, calls: list[dict]) -> Msg:
    d = ev["detail"]
    what = "appeal the denial" if d.get("kind") == "appeal" else "answer the payer's information request"
    parts: list[Part] = [{"type": "reasoning", "text": (
        f"The payer said: \"{d.get('reason')}\". Check whether the evidence answers it, then {what} "
        "using only cited evidence. If the evidence does not answer it, ask the clinic for records instead."
    )}]
    parts += _tool_parts(calls)
    if d.get("addressed"):
        text = f"Drafted the {'appeal' if d.get('kind') == 'appeal' else 'reply'} citing {len(d.get('evidence_ids') or [])} facts. Waiting for human approval."
    else:
        text = f"The evidence does not answer the payer yet: {d.get('explanation')} Task sent to the clinic."
    parts.append({"type": "text", "text": text})
    return _msg(ev, parts, _run_meta(run))


def _schedule(ev: dict, run: dict | None, calls: list[dict]) -> Msg:
    d = ev["detail"]
    parts: list[Part] = [{"type": "reasoning", "text": (
        "The payer approved, so the procedure can be booked. Take the first weekday slot at 09:00 at least "
        f"3 days ahead, then write the appointment to the EHR with the auth number {d.get('auth') or ''}.".rstrip()
    )}]
    parts += _tool_parts(calls)
    when = d.get("start", "")[:16].replace("T", " at ")
    if d.get("status") == "booked":
        text = f"Booked {d.get('service')} on {when} ({d.get('ehr_ref', '').replace('hapi:', '')}). Case closed."
    else:
        text = f"Proposed {d.get('service')} on {when}. {d.get('note', '')}"
    parts.append({"type": "text", "text": text})
    return _msg(ev, parts, _run_meta(run))


def _document(ev: dict) -> Msg:
    d = ev["detail"]
    return _msg(ev, [{"type": "text", "text": f"Added outside record \"{d.get('title')}\" ({d.get('chars')} characters)."}],
                role="user")


def build_thread(case: dict, events: list[dict], runs: dict[int, dict], calls: dict[int, list[dict]]) -> list[Msg]:
    """events: audit rows oldest first. runs/calls keyed by agent_run id."""
    out: list[Msg] = []
    pending_check: dict | None = None
    pending_sent: dict | None = None

    def add(msg: Msg, ev: dict, eligibility: dict | None = None) -> None:
        detail = {**ev["detail"], "reviewer": ev["actor"]} if ev["action"] == "review.decided" else ev["detail"]
        out.append({**msg, "card": card(ev["action"], detail, case, eligibility)})

    for ev in events:
        action = ev["action"]
        if action == "intake.case_created":
            add(_intake(ev, case), ev)
        elif action == "coverage.eligibility_checked":
            pending_check = ev
        elif action == "coverage.decided":
            add(_coverage(pending_check, ev, case), ev, (pending_check or {}).get("detail", {}).get("eligibility"))
            pending_check = None
        elif action == "evidence.collected":
            rid = ev["detail"].get("agent_run_id")
            add(_evidence(ev, runs.get(rid), calls.get(rid, [])), ev)
        elif action == "request.prepared":
            rid = ev["detail"].get("agent_run_id")
            add(_prepare(ev, runs.get(rid), calls.get(rid, [])), ev)
        elif action == "review.decided":
            add(_review(ev), ev)
        elif action == "submission.sent":
            pending_sent = ev
        elif action == "payer.responded":
            rid = ev["detail"].get("agent_run_id")
            add(_submit(pending_sent, ev, runs.get(rid), calls.get(rid, [])), ev)
        elif action == "followup.drafted":
            rid = ev["detail"].get("agent_run_id")
            add(_followup(ev, runs.get(rid), calls.get(rid, [])), ev)
        elif action == "appointment.booked":
            rid = ev["detail"].get("agent_run_id")
            add(_schedule(ev, runs.get(rid), calls.get(rid, [])), ev)
        elif action == "document.added":
            add(_document(ev), ev)
        elif action == "submission.failed":
            add(_msg(ev, [{"type": "text", "text": f"Submission failed: {ev['detail'].get('error')}"}]), ev)
        elif action == "browser.session":
            add(_msg(ev, [{"type": "text", "text": f"Browser session {ev['detail'].get('browser_session_id')}: {ev['detail'].get('steps')} steps, {ev['detail'].get('status')}."}]), ev)
        elif action == "policy.matched":
            rid = ev["detail"].get("agent_run_id")
            add(_policy(ev, runs.get(rid), calls.get(rid, [])), ev)
        else:
            add(_msg(ev, [{"type": "text", "text": action}]), ev)
    return out
