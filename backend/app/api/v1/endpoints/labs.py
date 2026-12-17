"""Laboratory results REST API endpoints preserving raw values, units, and fasting metadata."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.constants import LAB_MARKERS_BY_CATEGORY
from app.database.session import get_db
from app.models.labs import LaboratoryResult
from app.models.user import User
from app.schemas.observations import LabResultCreate, LabResultOut, LabResultUpdate
from app.security.dependencies import get_current_user, record_audit_log

router = APIRouter(prefix="/labs", tags=["Laboratory Results"])


@router.get("/catalog")
def get_lab_marker_catalog():
    """Return canonical laboratory panels and markers (including explicit CRP vs hs-CRP separation)."""
    return {cat.value: markers for cat, markers in LAB_MARKERS_BY_CATEGORY.items()}


@router.post("", response_model=LabResultOut, status_code=status.HTTP_201_CREATED)
def create_lab_result(
    payload: LabResultCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = LaboratoryResult(user_id=current_user.id, **payload.model_dump())
    db.add(row)
    db.flush()
    record_audit_log(db, user_id=current_user.id, action="lab_created", resource_type="laboratory_result", resource_id=row.id)
    db.commit()
    db.refresh(row)
    return row


@router.get("", response_model=list[LabResultOut])
def list_lab_results(
    category: str | None = Query(default=None),
    marker_code: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(LaboratoryResult).filter(
        LaboratoryResult.user_id == current_user.id,
        LaboratoryResult.is_deleted.is_(False),
    )
    if category:
        q = q.filter(LaboratoryResult.category == category)
    if marker_code:
        q = q.filter(LaboratoryResult.marker_code == marker_code)
    return q.order_by(LaboratoryResult.collected_at.desc()).offset(offset).limit(limit).all()


@router.get("/latest")
def get_latest_labs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(LaboratoryResult)
        .filter(LaboratoryResult.user_id == current_user.id, LaboratoryResult.is_deleted.is_(False))
        .order_by(LaboratoryResult.collected_at.desc())
        .all()
    )
    latest: dict[str, dict] = {}
    for r in rows:
        if r.marker_code not in latest:
            latest[r.marker_code] = {
                "latest": LabResultOut.model_validate(r).model_dump(),
                "previous": None,
            }
        elif latest[r.marker_code]["previous"] is None:
            latest[r.marker_code]["previous"] = LabResultOut.model_validate(r).model_dump()
    return latest


@router.get("/history", response_model=list[LabResultOut])
def get_labs_history(
    marker_code: str | None = Query(default=None),
    limit: int = Query(default=500, ge=1, le=2000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(LaboratoryResult).filter(
        LaboratoryResult.user_id == current_user.id,
        LaboratoryResult.is_deleted.is_(False),
    )
    if marker_code:
        q = q.filter(LaboratoryResult.marker_code == marker_code)
    return q.order_by(LaboratoryResult.collected_at.asc()).limit(limit).all()


@router.get("/{lab_id}", response_model=LabResultOut)
def get_lab_result(
    lab_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(LaboratoryResult)
        .filter(LaboratoryResult.id == lab_id, LaboratoryResult.user_id == current_user.id, LaboratoryResult.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Laboratory result not found")
    return row


@router.put("/{lab_id}", response_model=LabResultOut)
def update_lab_result(
    lab_id: str,
    payload: LabResultUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(LaboratoryResult)
        .filter(LaboratoryResult.id == lab_id, LaboratoryResult.user_id == current_user.id, LaboratoryResult.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Laboratory result not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    record_audit_log(db, user_id=current_user.id, action="lab_updated", resource_type="laboratory_result", resource_id=row.id)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{lab_id}")
def delete_lab_result(
    lab_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(LaboratoryResult)
        .filter(LaboratoryResult.id == lab_id, LaboratoryResult.user_id == current_user.id, LaboratoryResult.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Laboratory result not found")
    row.is_deleted = True
    row.deleted_at = datetime.now(timezone.utc)
    record_audit_log(db, user_id=current_user.id, action="lab_soft_deleted", resource_type="laboratory_result", resource_id=row.id)
    db.commit()
    return {"deleted": True, "id": row.id, "recoverable": True}
