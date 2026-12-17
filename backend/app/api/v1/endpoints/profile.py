"""Personal profile endpoints with immutable longitudinal profile change history."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User, UserProfile, UserProfileHistory
from app.schemas.auth import ProfileHistoryOut, ProfileOut, ProfileUpdate
from app.security.dependencies import get_current_user, record_audit_log

router = APIRouter(prefix="/profile", tags=["Personal Profile"])


def _get_or_create_profile(db: Session, user_id: str) -> UserProfile:
    prof = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    if prof is None:
        prof = UserProfile(user_id=user_id)
        db.add(prof)
        db.commit()
        db.refresh(prof)
    return prof


@router.get("", response_model=ProfileOut)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _get_or_create_profile(db, current_user.id)


@router.put("", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update personal profile while recording an immutable snapshot in profile history."""
    prof = _get_or_create_profile(db, current_user.id)
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(prof, field, value)

    snapshot = {
        "date_of_birth": prof.date_of_birth.isoformat() if prof.date_of_birth else None,
        "biological_sex": prof.biological_sex,
        "gender_identity": prof.gender_identity,
        "height_cm": prof.height_cm,
        "ethnicity_reference": prof.ethnicity_reference,
        "country_code": prof.country_code,
        "european_risk_region": prof.european_risk_region,
        "smoking_status": prof.smoking_status,
        "family_cvd_history": prof.family_cvd_history,
        "family_metabolic_history": prof.family_metabolic_history,
        "hypertension_status": prof.hypertension_status,
        "diabetes_status": prof.diabetes_status,
        "sleep_apnea_status": prof.sleep_apnea_status,
        "prior_cvd_status": prof.prior_cvd_status,
    }
    db.add(UserProfileHistory(user_id=current_user.id, snapshot=snapshot))
    record_audit_log(db, user_id=current_user.id, action="profile_updated", resource_type="user_profile", resource_id=prof.id)
    db.commit()
    db.refresh(prof)
    return prof


@router.get("/history", response_model=list[ProfileHistoryOut])
def get_profile_history(
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(UserProfileHistory)
        .filter(UserProfileHistory.user_id == current_user.id)
        .order_by(UserProfileHistory.recorded_at.desc())
        .limit(limit)
        .all()
    )
