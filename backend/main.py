"""Application entry point: `uvicorn backend.main:app`."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import tenancy
from .config import BASE, DEFAULT_SECRET, DEMO, SECRET, UPLOADS, VERSION
from .db import q  # noqa: F401  (re-exported for tests and scripts)
from .notify import scan, start_scanner
from .routers import analytics, auth, complaints, evidence, finance, imports, notifications, panchayats, projects, public, reports, staff
from .security import guard
from .seed import seed

if not DEMO and SECRET == DEFAULT_SECRET.encode():
    raise RuntimeError("Set APP_SECRET to a long random value when DEMO_MODE=0 (see .env.example).")

app = FastAPI(
    title="Geo-Tagged Panchayat Audit Dashboard",
    version=VERSION,
    description="Links sanctioned budgets with geo-tagged, time-stamped photos and citizen audits.",
)
app.middleware("http")(guard)
# imports before projects: "/api/projects/import" must not be read as a project id
for module in (auth, public, imports, panchayats, projects, finance, evidence, complaints, analytics, notifications, reports, staff):
    app.include_router(module.router)

seed()
tenancy.migrate()
scan()  # raise deadline / late stage / silent site notices once at start; start_scanner() repeats it
start_scanner()
app.mount("/uploads", StaticFiles(directory=str(UPLOADS)), name="uploads")
app.mount("/", StaticFiles(directory=str(BASE / "frontend"), html=True), name="ui")
