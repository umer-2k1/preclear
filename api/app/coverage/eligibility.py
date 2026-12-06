"""Build the 270 request and read the 271 response (SPEC-004). Pure functions."""

from dataclasses import dataclass, field
from typing import Any

# Stedi test mode accepts only its mock members. Each fictional payer maps to one (D-017).
MOCK_MEMBERS: dict[str, dict[str, str]] = {
    "Northwind Health": {"tradingPartnerServiceId": "61101", "memberId": "HUMANA123",
                         "firstName": "Jane", "lastName": "Doe", "dateOfBirth": "19750505"},
    "Summit Choice": {"tradingPartnerServiceId": "60054", "memberId": "AETNA12345",
                      "firstName": "Jane", "lastName": "Doe", "dateOfBirth": "20040404"},
    "Lakeshore HMO": {"tradingPartnerServiceId": "68069", "memberId": "AMBETTER123",
                      "firstName": "John", "lastName": "Doe", "dateOfBirth": "19940404"},
}

PROVIDER = {"organizationName": "Preclear Demo Clinic", "npi": "1999999984"}
SERVICE_TYPE = "30"  # health benefit plan coverage; the only code Stedi test mode supports
PA_WORDS = ("prior auth", "precert", "pre-cert", "authorization")


def payer_key(payer: str | None) -> str | None:
    """'Northwind Health PPO Gold' -> 'Northwind Health'. None when not a connected payer."""
    if not payer:
        return None
    return next((k for k in MOCK_MEMBERS if payer.lower().startswith(k.lower())), None)


def build_270(key: str, control_number: str) -> dict[str, Any]:
    m = MOCK_MEMBERS[key]
    return {
        "controlNumber": control_number,
        "tradingPartnerServiceId": m["tradingPartnerServiceId"],
        "provider": PROVIDER,
        "subscriber": {k: m[k] for k in ("memberId", "firstName", "lastName", "dateOfBirth")},
        "encounter": {"serviceTypeCodes": [SERVICE_TYPE]},
    }


@dataclass
class Eligibility:
    active: bool | None  # None = the 271 did not say
    plan: str | None = None
    payer_name: str | None = None
    member_id: str | None = None
    group_number: str | None = None
    pa_hints: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    control_number: str | None = None


def parse_271(d: dict[str, Any]) -> Eligibility:
    plans = d.get("planStatus") or []
    codes = {p.get("statusCode") for p in plans}
    if "1" in codes:
        active: bool | None = True
    elif codes & {"6", "7", "8"}:  # inactive / inactive pending
        active = False
    else:
        active = None

    plan = next((p["planDetails"] for p in plans if p.get("planDetails")), None)
    sub = d.get("subscriber") or {}

    hints: list[str] = []
    for b in d.get("benefitsInformation") or []:
        if b.get("authOrCertIndicator") == "Y":
            hints.append(f"Auth indicator Y for service types {','.join(b.get('serviceTypeCodes') or [])}")
        for info in b.get("additionalInformation") or []:
            text = (info.get("description") or "").strip()
            if text and any(w in text.lower() for w in PA_WORDS) and text not in hints:
                hints.append(text)

    errors = [f"{e.get('code', '')} {e.get('description', '')}".strip() for e in d.get("errors") or []]
    return Eligibility(
        active=active,
        plan=plan,
        payer_name=(d.get("payer") or {}).get("name"),
        member_id=sub.get("memberId"),
        group_number=sub.get("groupNumber"),
        pa_hints=hints[:5],
        errors=errors,
        control_number=d.get("controlNumber"),
    )
