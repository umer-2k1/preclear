from app.coverage.eligibility import build_270, parse_271, payer_key


def test_payer_key_matches_brand_prefix():
    assert payer_key("Northwind Health PPO Gold") == "Northwind Health"
    assert payer_key("lakeshore hmo select") == "Lakeshore HMO"
    assert payer_key("Acme Insurance") is None
    assert payer_key(None) is None


def test_build_270_uses_mock_member_and_stc_30():
    r = build_270("Summit Choice", "000000042")
    assert r["tradingPartnerServiceId"] == "60054"
    assert r["subscriber"]["memberId"] == "AETNA12345"
    assert r["encounter"]["serviceTypeCodes"] == ["30"]
    assert r["controlNumber"] == "000000042"


def test_parse_active_plan_and_subscriber():
    e = parse_271({
        "controlNumber": "123",
        "payer": {"name": "HUMANA"},
        "subscriber": {"memberId": "HUMANA123", "groupNumber": "11223344"},
        "planStatus": [{"statusCode": "1", "status": "Active Coverage", "planDetails": "Gold Plan"}],
    })
    assert e.active is True
    assert (e.plan, e.payer_name, e.member_id, e.group_number) == ("Gold Plan", "HUMANA", "HUMANA123", "11223344")


def test_parse_inactive_and_unknown():
    assert parse_271({"planStatus": [{"statusCode": "6"}]}).active is False
    assert parse_271({}).active is None


def test_parse_pa_hints_and_errors():
    e = parse_271({
        "benefitsInformation": [
            {"authOrCertIndicator": "Y", "serviceTypeCodes": ["MH"]},
            {"additionalInformation": [{"description": "Prior authorization may be required."},
                                       {"description": "Prior authorization may be required."},
                                       {"description": "OUTPATIENT MRI SCAN"}]},
        ],
        "errors": [{"code": "72", "description": "Invalid member ID"}],
    })
    assert e.pa_hints == ["Auth indicator Y for service types MH", "Prior authorization may be required."]
    assert e.errors == ["72 Invalid member ID"]
