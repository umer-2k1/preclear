import pytest

from app import llm


def test_roles_file_loads_and_only_known_roles():
    roles = llm.load_roles()
    assert set(roles) <= set(llm.ROLES)


def test_reasoning_role_has_model_and_fallbacks():
    models = llm.models_for("reasoning")
    assert len(models) >= 1


def test_unset_role_raises(monkeypatch):
    monkeypatch.setattr(llm, "load_roles", lambda: {"vision": {"model": None}})
    with pytest.raises(llm.RoleNotConfigured):
        llm.models_for("vision")


def test_claude_blocked_for_vision(monkeypatch):
    monkeypatch.setattr(llm, "load_roles", lambda: {"vision": {"model": "claude-haiku-5-5"}})
    with pytest.raises(ValueError):
        llm.models_for("vision")
