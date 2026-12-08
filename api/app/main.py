import shutil
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.config import get_settings
from app.portal import routes as portal_routes
from app.routes import audit, browser, cases, coverage, documents, ehr, evidence, followup, health, intake, mock_payer, policy, reviews, workflow

app = FastAPI(title="Preclear API", version=__version__)

settings = get_settings()


@app.middleware("http")
async def demo_key_guard(request: Request, call_next):
    """SPEC-017: on the public deploy, write actions need the demo key. Reads stay open."""
    if (settings.demo_key and request.method not in ("GET", "HEAD", "OPTIONS")
            and request.url.path.startswith("/api/")
            and request.headers.get("x-demo-key") != settings.demo_key):
        return JSONResponse({"detail": "Demo key needed for this action."}, status_code=401)
    return await call_next(request)


# Vite dev server, plus the deployed website (CORS_ORIGINS). In dev the web app proxies /api.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", *[o.strip() for o in settings.cors_origins.split(",") if o.strip()]],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def seed_demo_screenshots() -> None:
    """SPEC-017: a fresh host has no screenshots. Copy the bundled demo ones so snapshot cases show images."""
    shots = settings.screenshots_dir
    if shots.is_dir() and any(shots.iterdir()):
        return
    for snap in sorted((Path(__file__).resolve().parents[1] / "demo").glob("*/screenshots")):
        shutil.copytree(snap, shots, dirs_exist_ok=True)

app.include_router(health.router)
app.include_router(cases.router)
app.include_router(intake.router)
app.include_router(coverage.router)
app.include_router(evidence.router)
app.include_router(workflow.router)
app.include_router(policy.router)
app.include_router(reviews.router)
app.include_router(mock_payer.router)
app.include_router(documents.router)
app.include_router(followup.router)
app.include_router(audit.router)
app.include_router(portal_routes.router)
app.include_router(browser.router)
app.include_router(ehr.router)
