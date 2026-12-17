"""Anthropometric, cardiovascular vital, and body-composition observation endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.measurements import BodyCompositionMeasurement, Measurement
from app.models.user import User
from app.schemas.observations import (
    BodyCompositionCreate,
    BodyCompositionOut,
    MeasurementCreate,
    MeasurementOut,
    MeasurementUpdate,
)
from app.security.dependencies import get_current_user, record_audit_log

router = APIRouter(tags=["Measurements & Body Composition"])


@router.post("/measurements", response_model=MeasurementOut, status_code=status.HTTP_201_CREATED)
def create_measurement(
    payload: MeasurementCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Store a new dated anthropometric or cardiovascular observation (never overwrites history)."""
    row = Measurement(user_id=current_user.id, **payload.model_dump())
    db.add(row)
    db.flush()
    record_audit_log(db, user_id=current_user.id, action="measurement_created", resource_type="measurement", resource_id=row.id)
    db.commit()
    db.refresh(row)
    return row


@router.get("/measurements", response_model=list[MeasurementOut])
def list_measurements(
    measurement_type: str | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Measurement).filter(Measurement.user_id == current_user.id, Measurement.is_deleted.is_(False))
    if measurement_type:
        q = q.filter(Measurement.measurement_type == measurement_type)
    if start_date:
        q = q.filter(Measurement.measured_at >= start_date)
    if end_date:
        q = q.filter(Measurement.measured_at <= end_date)
    return q.order_by(Measurement.measured_at.desc()).offset(offset).limit(limit).all()


@router.get("/measurements/latest")
def get_latest_measurements(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return latest and previous observation per measurement_type for dashboard cards."""
    rows = (
        db.query(Measurement)
        .filter(Measurement.user_id == current_user.id, Measurement.is_deleted.is_(False))
        .order_by(Measurement.measured_at.desc())
        .all()
    )
    latest: dict[str, dict] = {}
    for r in rows:
        if r.measurement_type not in latest:
            latest[r.measurement_type] = {
                "latest": MeasurementOut.model_validate(r).model_dump(),
                "previous": None,
            }
        elif latest[r.measurement_type]["previous"] is None:
            latest[r.measurement_type]["previous"] = MeasurementOut.model_validate(r).model_dump()
    return latest


@router.get("/measurements/history", response_model=list[MeasurementOut])
def get_measurements_history(
    measurement_type: str | None = Query(default=None),
    limit: int = Query(default=500, ge=1, le=2000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Measurement).filter(Measurement.user_id == current_user.id, Measurement.is_deleted.is_(False))
    if measurement_type:
        q = q.filter(Measurement.measurement_type == measurement_type)
    return q.order_by(Measurement.measured_at.asc()).limit(limit).all()


@router.get("/measurements/{measurement_id}", response_model=MeasurementOut)
def get_measurement(
    measurement_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(Measurement)
        .filter(Measurement.id == measurement_id, Measurement.user_id == current_user.id, Measurement.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Measurement not found")
    return row


@router.put("/measurements/{measurement_id}", response_model=MeasurementOut)
def update_measurement(
    measurement_id: str,
    payload: MeasurementUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(Measurement)
        .filter(Measurement.id == measurement_id, Measurement.user_id == current_user.id, Measurement.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Measurement not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    record_audit_log(db, user_id=current_user.id, action="measurement_updated", resource_type="measurement", resource_id=row.id)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/measurements/{measurement_id}")
def delete_measurement(
    measurement_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Auditable soft-delete preserving recoverability."""
    row = (
        db.query(Measurement)
        .filter(Measurement.id == measurement_id, Measurement.user_id == current_user.id, Measurement.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Measurement not found")
    row.is_deleted = True
    row.deleted_at = datetime.now(timezone.utc)
    record_audit_log(db, user_id=current_user.id, action="measurement_soft_deleted", resource_type="measurement", resource_id=row.id)
    db.commit()
    return {"deleted": True, "id": row.id, "recoverable": True}


# --- Body Composition Endpoints ---


@router.post("/body-composition", response_model=BodyCompositionOut, status_code=status.HTTP_201_CREATED)
def create_body_composition(
    payload: BodyCompositionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Record a body-composition observation preserving exact method/device (e.g., RENPHO BIA vs DXA)."""
    data = payload.model_dump()
    # Derive fat_mass / fat_free_mass only if total_body_mass_kg & body_fat_percentage are in same session
    wt = data.get("total_body_mass_kg")
    bf = data.get("body_fat_percentage")
    if wt is not None and bf is not None:
        if data.get("fat_mass_kg") is None:
            data["fat_mass_kg"] = round(wt * bf / 100.0, 2)
        if data.get("fat_free_mass_kg") is None and data.get("fat_mass_kg") is not None:
            data["fat_free_mass_kg"] = round(wt - data["fat_mass_kg"], 2)

    row = BodyCompositionMeasurement(user_id=current_user.id, **data)
    db.add(row)
    db.flush()
    record_audit_log(db, user_id=current_user.id, action="body_comp_created", resource_type="body_composition", resource_id=row.id)
    db.commit()
    db.refresh(row)
    return row


@router.get("/body-composition", response_model=list[BodyCompositionOut])
def list_body_composition(
    method_type: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(BodyCompositionMeasurement).filter(
        BodyCompositionMeasurement.user_id == current_user.id,
        BodyCompositionMeasurement.is_deleted.is_(False),
    )
    if method_type:
        q = q.filter(BodyCompositionMeasurement.method_type == method_type)
    return q.order_by(BodyCompositionMeasurement.measured_at.desc()).offset(offset).limit(limit).all()


@router.get("/body-composition/latest", response_model=BodyCompositionOut | None)
def get_latest_body_composition(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(BodyCompositionMeasurement)
        .filter(
            BodyCompositionMeasurement.user_id == current_user.id,
            BodyCompositionMeasurement.is_deleted.is_(False),
        )
        .order_by(BodyCompositionMeasurement.measured_at.desc())
        .first()
    )


@router.delete("/body-composition/{record_id}")
def delete_body_composition(
    record_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(BodyCompositionMeasurement)
        .filter(
            BodyCompositionMeasurement.id == record_id,
            BodyCompositionMeasurement.user_id == current_user.id,
            BodyCompositionMeasurement.is_deleted.is_(False),
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Body composition record not found")
    row.is_deleted = True
    row.deleted_at = datetime.now(timezone.utc)
    record_audit_log(db, user_id=current_user.id, action="body_comp_soft_deleted", resource_type="body_composition", resource_id=row.id)
    db.commit()
    return {"deleted": True, "id": row.id, "recoverable": True}
