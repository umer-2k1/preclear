import pytest

from app.coverage.eligibility import Eligibility
from app.coverage.rules import decide

ACTIVE = Eligibility(active=True, plan="Gold Plan")


@pytest.mark.parametrize("payer,cpt,expected", [
    ("Northwind Health PPO Gold", "72148", "required"),
    ("Northwind Health PPO Gold", "72100", "not_required"),
    ("Summit Choice EPO", "73721", "required"),
    ("Lakeshore HMO Select", "74160", "required"),
    ("Summit Choice EPO", "99213", "unknown"),
])
def test_rule_table(payer, cpt, expected):
    assert decide(payer, cpt, ACTIVE).decision == expected


def test_rule_decisions_carry_source():
    assert decide("Northwind Health", "72148", ACTIVE).rule_source


def test_unknown_paths():
    assert decide(None, "72148", None).reason.startswith("Payer unknown")
    assert "not connected" in decide("Acme", "72148", None).reason
    assert "failed" in decide("Northwind Health", "72148", None, error="Stedi 500").reason
    assert "inactive" in decide("Northwind Health", "72148", Eligibility(active=False)).reason
    assert decide("Northwind Health", "72148", Eligibility(active=None)).decision == "unknown"
