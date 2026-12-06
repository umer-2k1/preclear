"""Stedi clearinghouse client: real-time eligibility (X12 270/271 as JSON)."""

from typing import Any

import httpx

from app.config import Settings, get_settings

ELIGIBILITY_PATH = "/change/medicalnetwork/eligibility/v3"


class StediClient:
    def __init__(self, settings: Settings | None = None, http: httpx.AsyncClient | None = None):
        self.s = settings or get_settings()
        self.http = http or httpx.AsyncClient(timeout=60)

    def _headers(self) -> dict[str, str]:
        # Stedi takes the raw key, no "Bearer" prefix.
        return {"Authorization": self.s.stedi_api_key, "Content-Type": "application/json"}

    async def eligibility(self, request: dict[str, Any]) -> dict[str, Any]:
        """Send a 270 (JSON form). In test mode only Stedi mock requests are accepted."""
        r = await self.http.post(self.s.stedi_base_url + ELIGIBILITY_PATH, json=request, headers=self._headers())
        if r.status_code >= 400:
            raise StediError(r.status_code, r.text[:300])
        return r.json()

    async def auth_ok(self) -> bool:
        """Cheap auth probe: an empty body gives 400 when the key is valid, 401/403 when not."""
        r = await self.http.post(self.s.stedi_base_url + ELIGIBILITY_PATH, json={}, headers=self._headers())
        return r.status_code not in (401, 403)

    async def aclose(self) -> None:
        await self.http.aclose()


class StediError(RuntimeError):
    def __init__(self, status: int, body: str):
        super().__init__(f"Stedi {status}: {body}")
        self.status = status
