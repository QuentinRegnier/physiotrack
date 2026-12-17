"""PhysioTrack FastAPI application entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.database.base import Base
from app.database.session import SessionLocal, engine
import app.models  # noqa: F401 - register all ORM models
from app.services.seed import seed_scientific_catalogs

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure tables exist and scientific reference catalogs are seeded idempotently on startup."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_scientific_catalogs(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="PhysioTrack API",
    version=settings.app_version,
    description=(
        "Personal scientific body composition, metabolic health, and physiological monitoring API. "
        "Informational monitoring platform complementing — never replacing — clinical medical care."
    ),
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Apply baseline privacy & security HTTP headers on every response."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response


app.include_router(api_v1_router)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/api/v1/docs",
        "health": "/api/v1/health",
    }
