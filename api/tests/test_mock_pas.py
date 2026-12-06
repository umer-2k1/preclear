import pytest

from app.mock_payer.pas import InvalidRequest, followup_response, respond, review_action
from app.request.context import RequestContext
from app.request.pas import build_bundle


def bundle(payer, cpt):
    return build_bundle(RequestContext("AUTH-1", "p", "Pat", None, None, "M1", payer, "Dr. X", cpt, "svc", ["M54.5"], "2026-12-06"))


@pytest.mark.parametrize("payer,cpt,code", [
    ("Lakeshore HMO Select", "74160", "A1"),
    ("Summit Choice EPO", "73721", "A4"),
    ("Lakeshore HMO Select", "62323", "A3"),
    ("Northwind Health PPO Gold", "72148", "A1"), ("Northwind Health PPO Gold", "97110", "A4"),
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


def test_followup_rules():
    assert review_action(followup_response({"kind": "info_reply", "preAuthRef": "PA-1"}))[0] == "A1"
    win = followup_response({"kind": "appeal", "preAuthRef": "PA-1", "attachments": [{"label": "Conservative therapy"}]})
    lose = followup_response({"kind": "appeal", "preAuthRef": "PA-1", "attachments": [{"label": "Imaging"}]})
    assert review_action(win)[:2] == ("A1", "Certified in total")
    assert review_action(lose)[0] == "A3"
    with pytest.raises(InvalidRequest):
        followup_response({"kind": "appeal"})
