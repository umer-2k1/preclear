"""Fictional payer portal (SPEC-009, D-025). In-memory, test login only. Mounted at /portal/northwind."""

import hashlib
import hmac
import secrets

from fastapi import APIRouter, Cookie, Form
from fastapi.responses import HTMLResponse, RedirectResponse

from app.config import get_settings
from app.mock_payer.pas import DEFAULT, OUTCOMES
from app.portal import pages

PAYER = "Northwind Health"
router = APIRouter(prefix="/portal/northwind", tags=["mock payer portal"], include_in_schema=False)

_sessions: dict[str, str] = {}  # cookie token -> user
_requests: dict[str, dict] = {}  # reference -> request


def decide(cpt: str) -> tuple[str, str, str | None]:
    return OUTCOMES.get((PAYER, cpt), DEFAULT)


def reference(member_id: str, cpt: str, clinical: str) -> str:
    """Same form, same reference: the portal does not create a second request for a resubmit."""
    return "NWH-" + hashlib.sha1(f"{member_id}:{cpt}:{clinical}".encode()).hexdigest()[:8].upper()


def _user(token: str | None) -> str | None:
    return _sessions.get(token or "")


def _to_login() -> RedirectResponse:
    return RedirectResponse("/portal/northwind/login", status_code=303)


@router.get("/login", response_class=HTMLResponse)
def login_page() -> str:
    return pages.login()


@router.post("/login")
def login(username: str = Form(""), password: str = Form("")):
    s = get_settings()
    ok = hmac.compare_digest(username, s.portal_user) and hmac.compare_digest(password, s.portal_password)
    if not ok:
        return HTMLResponse(pages.login("User ID or password is not correct."), status_code=401)
    token = secrets.token_urlsafe(16)
    _sessions[token] = username
    resp = RedirectResponse("/portal/northwind/", status_code=303)
    resp.set_cookie("nwh_session", token, httponly=True, samesite="lax")
    return resp


@router.get("/", response_class=HTMLResponse)
def home(nwh_session: str | None = Cookie(None)):
    user = _user(nwh_session)
    if not user:
        return _to_login()
    return pages.home(user, list(reversed(_requests.values())))


@router.get("/auth/new", response_class=HTMLResponse)
def new_page(nwh_session: str | None = Cookie(None)):
    return pages.new_auth() if _user(nwh_session) else _to_login()


@router.post("/auth/new")
def submit(nwh_session: str | None = Cookie(None), member_id: str = Form(""), dob: str = Form(""),
           patient: str = Form(""), cpt: str = Form(""), icd: str = Form(""), npi: str = Form(""),
           urgency: str = Form("routine"), clinical: str = Form("")):
    if not _user(nwh_session):
        return _to_login()
    if not all(v.strip() for v in (member_id, dob, patient, cpt, icd, npi, clinical)):
        return HTMLResponse(pages.new_auth("Please fill in every field."), status_code=422)
    ref = reference(member_id, cpt, clinical)
    if ref not in _requests:
        code, display, reason = decide(cpt)
        _requests[ref] = {"ref": ref, "patient": patient, "member_id": member_id, "cpt": cpt, "icd": icd,
                          "urgency": urgency, "code": code, "display": display, "reason": reason}
    return RedirectResponse(f"/portal/northwind/auth/{ref}", status_code=303)


@router.get("/auth/{ref}", response_class=HTMLResponse)
def view(ref: str, nwh_session: str | None = Cookie(None)):
    if not _user(nwh_session):
        return _to_login()
    r = _requests.get(ref)
    return pages.confirmation(r) if r else HTMLResponse(pages.page("Not found", "<h1>Request not found</h1>"), 404)
