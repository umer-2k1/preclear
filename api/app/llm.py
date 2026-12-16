"""LiteLLM access by role name. Code never names a model directly (D-009)."""

from functools import lru_cache
from typing import Any

import httpx
import litellm
import yaml

from app.config import get_settings

ROLES = ("reasoning", "extract", "vision", "computer")


class RoleNotConfigured(RuntimeError):
    pass


@lru_cache
def load_roles() -> dict[str, dict[str, Any]]:
    data = yaml.safe_load(get_settings().llm_roles_file.read_text()) or {}
    data.pop("prices", None)
    unknown = set(data) - set(ROLES)
    if unknown:
        raise ValueError(f"unknown roles in llm_roles.yaml: {sorted(unknown)}")
    return data


def models_for(role: str) -> list[str]:
    cfg = load_roles().get(role) or {}
    if not cfg.get("model"):
        raise RoleNotConfigured(f"no model set for role '{role}' in llm_roles.yaml")
    if role in ("vision", "computer") and "claude" in cfg["model"].lower():
        raise ValueError(f"role '{role}' must not use a Claude model")
    return [cfg["model"], *cfg.get("fallbacks", [])]


@lru_cache
def load_prices() -> dict[str, tuple[float, float]]:
    data = yaml.safe_load(get_settings().llm_roles_file.read_text()) or {}
    return {k: (float(v[0]), float(v[1])) for k, v in (data.get("prices") or {}).items()}


def estimate_cost(model: str | None, tokens_in: int, tokens_out: int) -> float:
    """List-price estimate in USD (D-024). Unknown model -> 0."""
    if not model:
        return 0.0
    price = load_prices().get(model.removeprefix("openai/"))
    if not price:
        return 0.0
    return round((tokens_in * price[0] + tokens_out * price[1]) / 1_000_000, 6)


USER_AGENT = "preclear/0.1"


async def complete(role: str, messages: list[dict[str, Any]], session: str = "preclear", **kw: Any) -> Any:
    """Chat completion for a role. Tries the main model, then each fallback.

    `session` is a stable ID per conversation (one agent run on one case). OpenCode Go
    routes and caches by it via the `x-opencode-session` header.
    """
    s = get_settings()
    last: Exception | None = None
    for model in models_for(role):
        try:
            return await litellm.acompletion(
                model=f"openai/{model}",
                api_base=s.opencode_base_url,
                api_key=s.opencode_api_key,
                messages=messages,
                metadata={"role": role},
                extra_headers={"x-opencode-session": session, "User-Agent": USER_AGENT},
                timeout=60,  # a stall here must raise so the next fallback model gets a turn
                **kw,
            )
        except Exception as e:  # noqa: BLE001 - try the next fallback
            last = e
    raise last  # type: ignore[misc]


async def list_models() -> list[str]:
    s = get_settings()
    async with httpx.AsyncClient(timeout=20) as http:
        r = await http.get(f"{s.opencode_base_url}/models", headers={"Authorization": f"Bearer {s.opencode_api_key}"})
        r.raise_for_status()
        return sorted(m["id"] for m in r.json().get("data", []))
