"""One read interface for every FHIR server we use (D-016)."""

from typing import Any, Protocol

import httpx

from app.config import get_settings
from app.integrations.epic import EpicClient

# Tag on every resource we seed, so HAPI reads only our demo data.
DEMO_TAG_SYSTEM = "urn:preclear:demo"
DEMO_TAG_CODE = "preclear-demo"

# Epic sandbox test patients (public, synthetic). See docs/integrations.md.
EPIC_PATIENTS = {
    "erXuFYUfucBZaryVksYEcMg3": "Camila Lopez",
    "eq081-VQEgP8drUUqCWzHfw3": "Derrick Lin",
    "egqBHVfQlt4Bw3XGXoxVxHg3": "Elijah Davis",
    "e0w0LEDCYtfckT6N.CkJKCw3": "Warren McGinnis",
}


class FhirSource(Protocol):
    name: str

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]: ...
    async def patient_ids(self) -> list[str]: ...
    async def aclose(self) -> None: ...


def entries(bundle: dict[str, Any], resource_type: str) -> list[dict[str, Any]]:
    """Resources of one type from a search Bundle (skips OperationOutcome entries)."""
    return [
        e["resource"]
        for e in bundle.get("entry", [])
        if e.get("resource", {}).get("resourceType") == resource_type
    ]


class EpicSource:
    name = "epic"

    def __init__(self) -> None:
        self.client = EpicClient()

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        return await self.client.get(path, params)

    async def patient_ids(self) -> list[str]:
        # Backend apps cannot list all Epic patients; we scan the known sandbox ones.
        return list(EPIC_PATIENTS)

    async def aclose(self) -> None:
        await self.client.aclose()


class HapiSource:
    name = "hapi"

    def __init__(self, base: str | None = None) -> None:
        self.base = (base or get_settings().hapi_fhir_base).rstrip("/")
        self.http = httpx.AsyncClient(timeout=30, headers={"Accept": "application/fhir+json", "Cache-Control": "no-cache"})  # fresh search results

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        r = await self.http.get(f"{self.base}/{path.lstrip('/')}", params=params)
        r.raise_for_status()
        return r.json()

    async def patient_ids(self) -> list[str]:
        b = await self.get("Patient", {"_tag": f"{DEMO_TAG_SYSTEM}|{DEMO_TAG_CODE}", "_count": 50, "_elements": "id"})
        return [p["id"] for p in entries(b, "Patient")]

    async def aclose(self) -> None:
        await self.http.aclose()


def get_source(name: str) -> FhirSource:
    if name == "epic":
        return EpicSource()
    if name == "hapi":
        return HapiSource()
    raise ValueError(f"unknown FHIR source: {name}")
