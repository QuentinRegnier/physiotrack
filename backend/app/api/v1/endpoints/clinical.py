"""Clinical records, medications, and longitudinal medical events endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.clinical import ClinicalRecord, MedicalEvent, Medication
from app.models.user import User
from app.schemas.observations import (
    ClinicalRecordCreate,
    ClinicalRecordOut,
    ClinicalRecordUpdate,
    MedicalEventCreate,
    MedicalEventOut,
    MedicationCreate,
    MedicationOut,
)
from app.security.dependencies import get_current_user, record_audit_log

router = APIRouter(tags=["Clinical Information"])


@router.post("/clinical-records", response_model=ClinicalRecordOut, status_code=status.HTTP_201_CREATED)
def create_clinical_record(
    payload: ClinicalRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = ClinicalRecord(user_id=current_user.id, **payload.model_dump())
    db.add(row)
    db.flush()
    record_audit_log(db, user_id=current_user.id, action="clinical_record_created", resource_type="clinical_record", resource_id=row.id)
    db.commit()
    db.refresh(row)
    return row


@router.get("/clinical-records", response_model=list[ClinicalRecordOut])
def list_clinical_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(ClinicalRecord)
        .filter(ClinicalRecord.user_id == current_user.id, ClinicalRecord.is_deleted.is_(False))
        .order_by(ClinicalRecord.created_at.desc())
        .all()
    )


@router.put("/clinical-records/{record_id}", response_model=ClinicalRecordOut)
def update_clinical_record(
    record_id: str,
    payload: ClinicalRecordUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(ClinicalRecord)
        .filter(ClinicalRecord.id == record_id, ClinicalRecord.user_id == current_user.id, ClinicalRecord.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinical record not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/clinical-records/{record_id}")
def delete_clinical_record(
    record_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(ClinicalRecord)
        .filter(ClinicalRecord.id == record_id, ClinicalRecord.user_id == current_user.id, ClinicalRecord.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinical record not found")
    row.is_deleted = True
    row.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"deleted": True, "id": row.id}


@router.post("/medications", response_model=MedicationOut, status_code=status.HTTP_201_CREATED)
def create_medication(
    payload: MedicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = Medication(user_id=current_user.id, **payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/medications", response_model=list[MedicationOut])
def list_medications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Medication)
        .filter(Medication.user_id == current_user.id, Medication.is_deleted.is_(False))
        .order_by(Medication.is_active.desc(), Medication.created_at.desc())
        .all()
    )


@router.delete("/medications/{med_id}")
def delete_medication(
    med_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(Medication)
        .filter(Medication.id == med_id, Medication.user_id == current_user.id, Medication.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medication not found")
    row.is_deleted = True
    row.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"deleted": True, "id": row.id}


@router.post("/medical-events", response_model=MedicalEventOut, status_code=status.HTTP_201_CREATED)
def create_medical_event(
    payload: MedicalEventCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = MedicalEvent(user_id=current_user.id, **payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/medical-events", response_model=list[MedicalEventOut])
def list_medical_events(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(MedicalEvent)
        .filter(MedicalEvent.user_id == current_user.id, MedicalEvent.is_deleted.is_(False))
        .order_by(MedicalEvent.event_date.desc())
        .all()
    )


@router.delete("/medical-events/{event_id}")
def delete_medical_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(MedicalEvent)
        .filter(MedicalEvent.id == event_id, MedicalEvent.user_id == current_user.id, MedicalEvent.is_deleted.is_(False))
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    row.is_deleted = True
    row.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"deleted": True, "id": row.id}
