"""System health, version, and operational status endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.references.registry import SCIENTIFIC_REFERENCES
from app.scientific.registry import ALL_INDICATORS

router = APIRouter(tags=["System"])
settings = get_settings()


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Docker & Portainer health check verifying API responsiveness and DB connectivity."""
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/version")
def version_info():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "api_version": "v1",
    }


@router.get("/system/status")
def system_status(db: Session = Depends(get_db)):
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "status": "operational" if db_ok else "degraded",
        "database_connected": db_ok,
        "registered_indicators": len(ALL_INDICATORS),
        "verified_scientific_references": len(SCIENTIFIC_REFERENCES),
        "supported_languages": ["en", "fr"],
        "privacy_mode": "local_first_no_third_party_telemetry",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
