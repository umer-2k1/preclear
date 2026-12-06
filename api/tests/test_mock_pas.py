import pytest

from app.mock_payer.pas import InvalidRequest, respond, review_action
from app.request.context import RequestContext
from app.request.pas import build_bundle


def bundle(payer, cpt):
    return build_bundle(RequestContext("AUTH-1", "p", "Pat", None, None, "M1", payer, "Dr. X", cpt, "svc", ["M54.5"], "2026-12-06"))


@pytest.mark.parametrize("payer,cpt,code", [
    ("Lakeshore HMO Select", "74160", "A1"),
    ("Summit Choice EPO", "73721", "A4"),
    ("Lakeshore HMO Select", "62323", "A3"),
    ("Northwind Health PPO Gold", "72148", "A4"),
])
def test_outcomes_by_payer_and_cpt(payer, cpt, code):
    r = respond(bundle(payer, cpt))
    assert r["resourceType"] == "ClaimResponse" and r["outcome"] == "complete"
    assert review_action(r)[0] == code
    assert r["preAuthRef"].startswith("PA-")


def test_denial_carries_reason():
    assert review_action(respond(bundle("Lakeshore HMO Select", "62323")))[2] == "Conservative therapy duration not documented"


def test_rejects_non_preauth_claims():
    b = bundle("Lakeshore HMO", "74160")
    b["entry"][0]["resource"]["use"] = "claim"
    with pytest.raises(InvalidRequest):
        respond(b)
