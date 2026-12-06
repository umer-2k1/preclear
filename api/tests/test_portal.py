from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app
from app.portal.routes import decide, reference

FORM = {"member_id": "HUMANA123", "dob": "1979-03-02", "patient": "Maria Lopez", "cpt": "72148",
        "icd": "M54.16", "npi": "1999999984", "urgency": "routine", "clinical": "6 weeks PT, no relief."}


def _signed_in() -> TestClient:
    c = TestClient(app)
    s = get_settings()
    r = c.post("/portal/northwind/login", data={"username": s.portal_user, "password": s.portal_password},
               follow_redirects=False)
    assert r.status_code == 303
    return c


def test_bad_login_and_guard():
    c = TestClient(app)
    assert c.post("/portal/northwind/login", data={"username": "x", "password": "y"}).status_code == 401
    assert c.get("/portal/northwind/auth/new", follow_redirects=False).status_code == 303


def test_submit_shows_decision_once():
    c = _signed_in()
    r = c.post("/portal/northwind/auth/new", data=FORM)
    assert "Certified in total" in r.text and 'data-code="A1"' in r.text
    again = c.post("/portal/northwind/auth/new", data=FORM)
    assert again.url == r.url  # same form, same reference


def test_missing_field():
    assert _signed_in().post("/portal/northwind/auth/new", data={**FORM, "icd": ""}).status_code == 422


def test_reference_and_decide():
    assert reference("a", "b", "c") == reference("a", "b", "c") != reference("a", "b", "d")
    assert decide("72148")[0] == "A1" and decide("99999")[0] == "A4"
