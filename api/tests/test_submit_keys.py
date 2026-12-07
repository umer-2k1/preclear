from app.request.service import payload_hash
from app.request.submit import RESULT, idempotency_key


def test_payload_hash_ignores_key_order():
    assert payload_hash({"a": 1, "b": [1, 2]}) == payload_hash({"b": [1, 2], "a": 1})


def test_idempotency_key_is_stable_per_case_and_payload():
    h = payload_hash({"x": 1})
    assert idempotency_key("AUTH-1", h) == idempotency_key("AUTH-1", h)
    assert idempotency_key("AUTH-1", h) != idempotency_key("AUTH-2", h)


def test_review_actions_map_to_case_states():
    assert RESULT["A1"][:2] == ("schedule", "agent_working")  # SPEC-013: book after approval
    assert RESULT["A3"][:2] == ("follow_up", "denied")
    assert RESULT["A4"][:2] == ("follow_up", "payer_pended")


def test_channel_for_payer():
    from app.request.submit import channel_for
    assert channel_for("Northwind Health PPO Gold") == "portal"
    assert channel_for("Lakeshore HMO Select") == "pas"
    assert channel_for(None) == "pas"
