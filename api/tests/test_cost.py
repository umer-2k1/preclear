from app.llm import estimate_cost, load_roles


def test_known_model_cost():
    assert estimate_cost("deepseek-v4-pro", 1_000_000, 1_000_000) == round(0.55 + 2.19, 6)


def test_prefixed_and_unknown_models():
    assert estimate_cost("openai/deepseek-v4.1-flash", 1_000_000, 0) == 0.27
    assert estimate_cost("mystery", 100, 100) == 0
    assert estimate_cost(None, 100, 100) == 0


def test_prices_not_a_role():
    assert "prices" not in load_roles()
