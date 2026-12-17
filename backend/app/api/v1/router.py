"""API v1 router assembling all PhysioTrack domain endpoints."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    alerts,
    assessment,
    auth,
    clinical,
    export_import,
    indicators,
    labs,
    measurements,
    optimization,
    profile,
    progress,
    references,
    system,
)

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(auth.router)
api_v1_router.include_router(profile.router)
api_v1_router.include_router(measurements.router)
api_v1_router.include_router(labs.router)
api_v1_router.include_router(clinical.router)
api_v1_router.include_router(indicators.router)
api_v1_router.include_router(references.router)
api_v1_router.include_router(assessment.router)
api_v1_router.include_router(alerts.router)
api_v1_router.include_router(optimization.router)
api_v1_router.include_router(progress.router)
api_v1_router.include_router(export_import.router)
api_v1_router.include_router(system.router)
