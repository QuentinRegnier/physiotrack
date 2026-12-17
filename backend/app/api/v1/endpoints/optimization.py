"""Personalized Multi-Objective Target Optimization endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.system import OptimizationResult
from app.models.user import User
from app.schemas.scientific import OptimizationOut
from app.security.dependencies import get_current_user
from app.services.assessment_service import run_and_persist_optimization

router = APIRouter(prefix="/optimization", tags=["Target Optimization"])


def _latest_or_run(db: Session, user_id: str) -> OptimizationResult:
    latest = (
        db.query(OptimizationResult)
        .filter(OptimizationResult.user_id == user_id)
        .order_by(OptimizationResult.computed_at.desc())
        .first()
    )
    if latest is None:
        latest = run_and_persist_optimization(db, user_id)
    return latest


@router.post("/run", response_model=OptimizationOut)
def run_optimization_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return run_and_persist_optimization(db, current_user.id)


@router.get("/latest", response_model=OptimizationOut)
def get_latest_optimization(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _latest_or_run(db, current_user.id)


@router.get("/weight-range")
def get_weight_range(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest = _latest_or_run(db, current_user.id)
    return {
        "status": latest.status,
        "confidence_level": latest.confidence_level,
        "weight_range": latest.weight_range,
        "summary_message_en": latest.summary_message_en,
        "summary_message_fr": latest.summary_message_fr,
    }


@router.get("/body-composition")
def get_body_composition_targets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest = _latest_or_run(db, current_user.id)
    return {
        "status": latest.status,
        "body_composition_targets": latest.body_composition_targets,
        "pareto_frontier": latest.pareto_frontier,
        "forbes_projection": latest.forbes_projection,
    }


@router.get("/uncertainty")
def get_optimization_uncertainty(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest = _latest_or_run(db, current_user.id)
    return {
        "confidence_level": latest.confidence_level,
        "uncertainty_analysis": latest.uncertainty_analysis,
        "missing_inputs": latest.missing_inputs,
        "limitations": latest.limitations,
    }
