"""Epic on FHIR backend-services client (SMART client credentials, RS384 JWT)."""

import time
import uuid
from typing import Any

import httpx
import jwt

from app.config import Settings, get_settings


def build_client_assertion(s: Settings, now: int | None = None) -> str:
    """Signed JWT that proves our identity to Epic. Epic requires exp <= 5 min after iat."""
    now = now or int(time.time())
    claims = {
        "iss": s.epic_client_id,
        "sub": s.epic_client_id,
        "aud": s.epic_token_url,
        "jti": str(uuid.uuid4()),
        "iat": now,
        "nbf": now,
        "exp": now + 240,
    }
    headers = {"kid": s.epic_kid, "jku": s.epic_jwks_url, "typ": "JWT"}
    key = s.epic_private_key.replace("\\n", "\n").encode() if s.epic_private_key else s.epic_private_key_path.read_bytes()
    return jwt.encode(claims, key, algorithm="RS384", headers=headers)


class EpicClient:
    def __init__(self, settings: Settings | None = None, http: httpx.AsyncClient | None = None):
        self.s = settings or get_settings()
        self.http = http or httpx.AsyncClient(timeout=30)
        self._token: str | None = None
        self._token_exp = 0.0

    async def token(self) -> str:
        # Reuse the token until 60 s before it expires.
        if self._token and time.time() < self._token_exp - 60:
            return self._token
        r = await self.http.post(
            self.s.epic_token_url,
            data={
                "grant_type": "client_credentials",
                "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
                "client_assertion": build_client_assertion(self.s),
            },
        )
        if r.status_code != 200:
            raise EpicError(f"token request failed: {r.status_code} {r.text[:200]}")
        body = r.json()
        self._token = body["access_token"]
        self._token_exp = time.time() + int(body.get("expires_in", 300))
        return self._token

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """GET a FHIR resource or search, path relative to the R4 base (e.g. 'Patient/123')."""
        r = await self.http.get(
            f"{self.s.epic_fhir_base}/{path.lstrip('/')}",
            params=params,
            headers={"Authorization": f"Bearer {await self.token()}", "Accept": "application/fhir+json"},
        )
        if r.status_code != 200:
            raise EpicError(f"GET {path} failed: {r.status_code} {r.text[:200]}")
        return r.json()

    async def aclose(self) -> None:
        await self.http.aclose()


class EpicError(RuntimeError):
    pass
