"""Coverage decision: PA required / not required / unknown (SPEC-004, D-017). Pure functions."""

from dataclasses import dataclass
from typing import Literal

from app.coverage.eligibility import Eligibility, payer_key

Decision = Literal["required", "not_required", "unknown"]
RULE_SOURCE = "Preclear demo payer rule table (fictional payers)"

# (payer, CPT) -> PA required? Pairs not listed are unknown, never "no".
PA_RULES: dict[tuple[str, str], bool] = {
    ("Northwind Health", "72148"): True,   # MRI lumbar spine
    ("Northwind Health", "97110"): True,   # physical therapy
    ("Northwind Health", "62323"): True,   # lumbar epidural injection
    ("Northwind Health", "72100"): False,  # X-ray lumbar spine
    ("Summit Choice", "73721"): True,      # MRI knee
    ("Lakeshore HMO", "74160"): True,      # CT abdomen with contrast
    ("Lakeshore HMO", "62323"): True,
}


@dataclass
class CoverageDecision:
    decision: Decision
    reason: str
    rule_source: str | None = None


def decide(payer: str | None, cpt: str, elig: Eligibility | None, error: str | None = None) -> CoverageDecision:
    key = payer_key(payer)
    if payer is None:
        return CoverageDecision("unknown", "Payer unknown: no Coverage on the order")
    if key is None:
        return CoverageDecision("unknown", f"Payer '{payer}' is not connected")
    if error:
        return CoverageDecision("unknown", f"Eligibility check failed: {error}")
    if elig is None or elig.active is None:
        return CoverageDecision("unknown", "271 did not state coverage status")
    if elig.active is False:
        return CoverageDecision("unknown", "Coverage inactive on the 271")

    rule = PA_RULES.get((key, cpt))
    if rule is None:
        return CoverageDecision("unknown", f"No {key} rule for CPT {cpt}")
    if rule:
        return CoverageDecision("required", f"{key} requires prior auth for CPT {cpt}", RULE_SOURCE)
    return CoverageDecision("not_required", f"{key} does not require prior auth for CPT {cpt}", RULE_SOURCE)
