"""Plain-language card for each agent step (SPEC-014, D-027). Pure functions, no codes in titles or summaries."""

from typing import Any

AGENT = {
    "intake": "Intake agent",
    "coverage": "Insurance agent",
    "evidence": "Chart agent",
    "policy": "Rules agent",
    "prepare": "Request agent",
    "review": "You",
    "submit": "Submit agent",
    "portal": "Browser agent",
    "followup": "Follow-up agent",
    "schedule": "Scheduling agent",
    "document": "You",
    "other": "Agent",
}


def _first(case: dict) -> str:
    return ((case.get("patient_name") or "the patient").split() or ["the patient"])[0]


def _service(case: dict) -> str:
    return (case.get("service_display") or "the test").rstrip(".")


def _article(text: str) -> str:
    """'an MRI ...', 'a CT scan ...'. Other orders, such as physical therapy, take no article."""
    if not text[:2].isupper():
        return text
    return f"{'an' if text[0] in 'AEFHILMNORSX' else 'a'} {text}"


def _lower(text: str) -> str:
    """Lower the first letter for use inside a sentence, but keep acronyms such as MRI or CT."""
    return text if text[:2].isupper() else text[:1].lower() + text[1:]


def _card(kind: str, title: str, summary: str, tone: str = "ok", **extra: Any) -> dict:
    return {"kind": kind, "agent": AGENT[kind], "title": title, "summary": summary, "tone": tone, **extra}


def card(action: str, d: dict, case: dict, eligibility: dict | None = None) -> dict:
    """tone: ok (green), warn (amber, waits on someone), bad (red), info (gray)."""
    name = _first(case)
    if action == "intake.case_created":
        return _card("intake", "New order received from the EHR",
                     f"The doctor ordered {_article(_lower(_service(case)))} for {case.get('patient_name') or 'a patient'}. "
                     "A case was opened to get the insurer's approval.", "info")
    if action == "coverage.decided":
        e = eligibility or {}
        plan = case.get("payer") or "No insurance on file"
        active = "is active" if e.get("active") else ("could not be confirmed" if e else "was found in the chart")
        first = f"{plan} {active}." if case.get("payer") else "No insurance was found in the chart."
        then = {
            "required": ("This test needs the insurer's approval before it can be done.", "ok"),
            "not_required": ("This test does not need approval. The case is closed.", "ok"),
            "unknown": ("It is not clear if approval is needed, so a person must check.", "warn"),
        }[d.get("decision", "unknown")]
        return _card("coverage", f"Checked {name}'s insurance", f"{first} {then[0]}", then[1])
    if action == "evidence.collected":
        total = d.get("fhir_facts", 0) + d.get("note_facts", 0)
        if d.get("document_id"):
            title, src = "Read the outside record", "the record"
        else:
            notes = d.get("notes", 0)
            title, src = f"Read {name}'s chart and {notes} doctor note{'s' if notes != 1 else ''}", "the chart"
        extra = f" {d['dropped']} could not be matched to the text and were left out." if d.get("dropped") else ""
        return _card("evidence", title, f"Found {total} facts. Each one is copied word for word from {src}.{extra}",
                     "ok", document_id=d.get("document_id"))
    if action == "policy.matched":
        if not d.get("policy_id"):
            return _card("policy", "Looked for the insurer's rules", "No rules are on file for this test, so a person must review it.", "warn")
        met, n = d.get("met", 0), d.get("met", 0) + d.get("not_met", 0) + d.get("unknown", 0)
        gaps = n - met
        extra = {"policy_title": d.get("policy_title"), "results": d.get("results")}
        if not gaps:
            return _card("policy", "Compared the chart with the insurer's rules", f"All {n} rules are met.", "ok", **extra)
        return _card("policy", "Compared the chart with the insurer's rules",
                     f"{met} of {n} rules are met. {gaps} item{'s are' if gaps > 1 else ' is'} missing, so the clinic got a task to find it.",
                     "bad", **extra)
    if action == "request.prepared":
        return _card("prepare", "Wrote the approval request",
                     f"A request and a letter, backed by {d.get('supports', 0)} facts from the chart. "
                     "Nothing is sent until you approve it.", "warn")
    if action == "review.decided":
        ok = d.get("decision") == "approved"
        who = d.get("reviewer") or "A person"
        text = f"Comment: {d['comment']}" if d.get("comment") else ("The agents can send it now." if ok else "The request was stopped.")
        return _card("review", f"{who} {'approved sending' if ok else 'stopped'} the request", text, "ok" if ok else "bad")
    if action == "browser.session":
        ok = d.get("status") == "done"
        return _card("portal", "Filled in the insurer's website",
                     f"Signed in, typed the request into the form and submitted it, in {d.get('steps', 0)} steps with a screenshot of each."
                     if ok else f"The website step failed: {d.get('error') or 'unknown error'}.", "ok" if ok else "bad",
                     browser_session_id=d.get("browser_session_id"))
    if action == "payer.responded":
        how = "on the insurer's website" if d.get("channel") == "portal" else "to the insurer electronically"
        what = {"appeal": "the appeal", "info_reply": "the reply"}.get(d.get("kind") or "", "the request")
        code, reason, ref = d.get("review_action"), d.get("reason"), d.get("preAuthRef")
        if code == "A1":
            return _card("submit", "The insurer approved it", f"Sent {what} {how}. Approval number {ref}.", "ok")
        if code == "A3":
            return _card("submit", "The insurer said no", f"Sent {what} {how}. Reason given: {reason or 'none'}.", "bad")
        return _card("submit", "The insurer asked for more information", f"Sent {what} {how}. They asked: {reason or 'more details'}.", "warn")
    if action == "submission.failed":
        return _card("submit", "Could not send the request", f"{d.get('error') or 'Unknown error'}. A person must retry.", "bad")
    if action == "followup.drafted":
        appeal = d.get("kind") == "appeal"
        if d.get("addressed"):
            return _card("followup", "Wrote an appeal" if appeal else "Wrote a reply to the insurer",
                         f"It answers \"{d.get('reason')}\" with {len(d.get('evidence_ids') or [])} facts from the chart. "
                         "Nothing is sent until you approve it.", "warn")
        return _card("followup", "The chart does not answer the insurer yet",
                     f"The insurer asked: \"{d.get('reason')}\". The clinic got a task to find the records.", "bad")
    if action == "appointment.booked":
        start = d.get("start") or ""
        when = f"{start[:10]} at {start[11:16]}" if len(start) >= 16 else "a time to confirm"
        if d.get("status") == "booked":
            return _card("schedule", f"Booked the {_lower(_service(case).split(',')[0])}",
                         f"{when}, saved in the EHR with approval number {d.get('auth')}. The patient can come in.", "ok")
        return _card("schedule", "Picked a time for the test", f"{when}. {d.get('note') or ''}".strip(), "warn")
    if action == "document.added":
        return _card("document", "Added an outside record", f"\"{d.get('title')}\" ({d.get('chars')} characters). The agents will read it.", "info")
    return _card("other", action.replace(".", " ").replace("_", " ").capitalize(), "", "info")
