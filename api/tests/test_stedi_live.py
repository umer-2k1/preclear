import pytest

from app.coverage.eligibility import build_270, parse_271
from app.integrations.stedi import StediClient


@pytest.mark.live
async def test_northwind_mock_is_active():
    client = StediClient()
    try:
        e = parse_271(await client.eligibility(build_270("Northwind Health", "000000001")))
    finally:
        await client.aclose()
    assert e.active is True
    assert e.plan
