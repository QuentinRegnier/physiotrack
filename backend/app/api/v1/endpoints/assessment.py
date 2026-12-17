"""Risk Assessment and Data Quality endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.system import Assessment
from app.models.user import User, UserProfile
from app.references.evaluator import serialize_threshold_bands
from app.schemas.scientific import AssessmentOut
from app.scientific.registry import INDICATORS_BY_ID
from app.security.dependencies import get_current_user
from app.services.assessment_service import _compute_age_years, run_full_assessment

router = APIRouter(prefix="/assessment", tags=["Risk Assessment"])


def _hydrate_assessment_snapshot(db: Session, user_id: str, assessment: Assessment) -> Assessment:
    """Ensure older persisted indicator snapshots include reference_bands and formula metadata."""
    snap = assessment.indicator_snapshot
    if not isinstance(snap, dict) or not snap:
        return assessment

    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    sex = profile.biological_sex if profile and profile.biological_sex else "not_provided"
    age_years = _compute_age_years(profile.date_of_birth) if profile else None

    updated: dict = {}
    changed = False
    for ind_id, item in snap.items():
        if not isinstance(item, dict):
            updated[ind_id] = item
            continue
        item_copy = dict(item)
        if not item_copy.get("reference_bands"):
            bands = serialize_threshold_bands(ind_id, sex=sex, age_years=age_years)
            if bands:
                item_copy["reference_bands"] = bands
                changed = True
            elif "reference_bands" not in item_copy:
                item_copy["reference_bands"] = []
                changed = True
        if not item_copy.get("formula") and ind_id in INDICATORS_BY_ID:
            item_copy["formula"] = INDICATORS_BY_ID[ind_id].metadata.formula
            changed = True
        updated[ind_id] = item_copy

    if changed:
        assessment.indicator_snapshot = updated
    return assessment


def _latest_or_run(db: Session, user_id: str) -> Assessment:
    latest = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .order_by(Assessment.assessed_at.desc())
        .first()
    )
    if latest is None:
        latest = run_full_assessment(db, user_id)
    return _hydrate_assessment_snapshot(db, user_id, latest)


@router.post("/run", response_model=AssessmentOut)
def run_assessment_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Execute full physiological assessment: data quality, indicators, thresholds, FSM & combined alerts."""
    return run_full_assessment(db, current_user.id)


@router.get("/latest", response_model=AssessmentOut)
def get_latest_assessment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _latest_or_run(db, current_user.id)


@router.get("/history", response_model=list[AssessmentOut])
def get_assessment_history(
    limit: int = Query(default=30, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Assessment)
        .filter(Assessment.user_id == current_user.id)
        .order_by(Assessment.assessed_at.desc())
        .limit(limit)
        .all()
    )
    return [_hydrate_assessment_snapshot(db, current_user.id, r) for r in rows]


@router.get("/individual")
def get_individual_assessment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest = _latest_or_run(db, current_user.id)
    return {
        "assessed_at": latest.assessed_at.isoformat(),
        "findings": latest.individual_findings,
    }


@router.get("/combined")
def get_combined_assessment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest = _latest_or_run(db, current_user.id)
    return {
        "assessed_at": latest.assessed_at.isoformat(),
        "findings": latest.combined_findings,
    }


@router.get("/data-quality")
def get_data_quality_assessment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest = _latest_or_run(db, current_user.id)
    return {
        "assessed_at": latest.assessed_at.isoformat(),
        "report": latest.data_quality_report,
        "missing_priority_data": latest.missing_priority_data,
    }
