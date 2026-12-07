from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.portal import routes as portal_routes
from app.routes import audit, browser, cases, coverage, documents, ehr, evidence, followup, health, intake, mock_payer, policy, reviews, workflow

app = FastAPI(title="Preclear API", version=__version__)

# Vite dev server. In dev the web app also proxies /api, so this is a fallback.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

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
