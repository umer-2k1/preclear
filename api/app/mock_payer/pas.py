"""Da Vinci PAS Claim/$submit mock: returns a ClaimResponse with X12 review action codes (D-022). Pure."""

import hashlib
from typing import Any

from app.coverage.eligibility import payer_key

REVIEW_ACTION = "https://codesystem.x12.org/005010/306"

# (payer, CPT) -> (X12 306 code, display, reason). Drives the demo's approved / pended / denied paths.
OUTCOMES: dict[tuple[str, str], tuple[str, str, str | None]] = {
    ("Lakeshore HMO", "74160"): ("A1", "Certified in total", None),
    ("Summit Choice", "73721"): ("A4", "Pended", "Additional information requested: weight-bearing X-ray report"),
    ("Northwind Health", "72148"): ("A1", "Certified in total", None),  # via the portal (SPEC-009)
    ("Lakeshore HMO", "62323"): ("A3", "Not certified", "Conservative therapy duration not documented"),
}
DEFAULT = ("A4", "Pended", "Under clinical review")


class InvalidRequest(ValueError):
    pass


def _claim(bundle: dict[str, Any]) -> dict[str, Any]:
    if bundle.get("resourceType") != "Bundle":
        raise InvalidRequest("body must be a FHIR Bundle")
    claim = next((e["resource"] for e in bundle.get("entry", []) if e.get("resource", {}).get("resourceType") == "Claim"), None)
    if claim is None or claim.get("use") != "preauthorization":
        raise InvalidRequest("Bundle must contain a Claim with use=preauthorization")
    if not claim.get("item"):
        raise InvalidRequest("Claim has no item")
    return claim


def respond(bundle: dict[str, Any]) -> dict[str, Any]:
    claim = _claim(bundle)
    insurer = next((e["resource"]["name"] for e in bundle["entry"] if e["resource"]["resourceType"] == "Organization"), "")
    cpt = claim["item"][0]["productOrService"]["coding"][0]["code"]
    code, display, reason = OUTCOMES.get((payer_key(insurer) or "", cpt), DEFAULT)
    ref = "PA-" + hashlib.sha1(f"{claim['id']}:{cpt}".encode()).hexdigest()[:10].upper()
    review = {"url": "http://hl7.org/fhir/us/davinci-pas/StructureDefinition/extension-reviewAction",
              "extension": [{"url": "code", "valueCodeableConcept": {"coding": [
                  {"system": REVIEW_ACTION, "code": code, "display": display}]}}]}
    if reason:
        review["extension"].append({"url": "reasonCode", "valueCodeableConcept": {"text": reason}})
    return {
        "resourceType": "ClaimResponse",
        "id": f"resp-{claim['id']}",
        "status": "active",
        "use": "preauthorization",
        "outcome": "complete",
        "request": {"reference": f"Claim/{claim['id']}"},
        "insurer": {"display": insurer},
        "preAuthRef": ref,
        "item": [{"itemSequence": 1, "extension": [review], "adjudication": [{"category": {"text": "submitted"}}]}],
        "disposition": display + (f": {reason}" if reason else ""),
    }


def review_action(resp: dict[str, Any]) -> tuple[str, str, str | None]:
    """(code, display, reason) from a ClaimResponse."""
    ext = resp["item"][0]["extension"][0]["extension"]
    coding = ext[0]["valueCodeableConcept"]["coding"][0]
    reason = next((e["valueCodeableConcept"]["text"] for e in ext if e["url"] == "reasonCode"), None)
    return coding["code"], coding["display"], reason


def followup_response(body: dict[str, Any]) -> dict[str, Any]:
    """Answer to an info reply or an appeal (SPEC-010). Same ClaimResponse shape as respond()."""
    kind, ref = body.get("kind"), body.get("preAuthRef")
    if kind not in ("info_reply", "appeal") or not ref:
        raise InvalidRequest("body needs kind (info_reply | appeal) and preAuthRef")
    labels = {str(a.get("label", "")).lower() for a in body.get("attachments") or []}
    if kind == "info_reply" or "conservative therapy" in labels:
        code, display, reason = "A1", "Certified in total", ("Appeal overturned" if kind == "appeal" else None)
    else:
        code, display, reason = "A3", "Not certified", "Appeal upheld: conservative therapy still not documented"
    review = {"url": "http://hl7.org/fhir/us/davinci-pas/StructureDefinition/extension-reviewAction",
              "extension": [{"url": "code", "valueCodeableConcept": {"coding": [
                  {"system": REVIEW_ACTION, "code": code, "display": display}]}}]}
    if reason:
        review["extension"].append({"url": "reasonCode", "valueCodeableConcept": {"text": reason}})
    return {"resourceType": "ClaimResponse", "id": f"resp-{ref}-{kind}", "status": "active", "use": "preauthorization",
            "outcome": "complete", "preAuthRef": ref, "item": [{"itemSequence": 1, "extension": [review]}],
            "disposition": display + (f": {reason}" if reason else "")}
