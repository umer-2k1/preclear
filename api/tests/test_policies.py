from app.coverage.rules import PA_RULES
from app.policy.policies import POLICIES, policy_for


def test_policy_for_matches_payer_brand():
    p = policy_for("Northwind Health PPO Gold", "72148")
    assert p and p.id == "NWH-IMG-014" and len(p.criteria) == 4


def test_no_policy_for_unknown_pair_or_payer():
    assert policy_for("Northwind Health", "99999") is None
    assert policy_for(None, "72148") is None


def test_every_pa_required_rule_has_a_policy():
    required = {k for k, v in PA_RULES.items() if v}
    assert required <= set(POLICIES)


def test_criterion_ids_unique_per_policy():
    for p in POLICIES.values():
        ids = [c.id for c in p.criteria]
        assert len(ids) == len(set(ids))
