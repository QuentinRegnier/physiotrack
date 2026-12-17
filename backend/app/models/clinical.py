"""Clinical records, medications, and longitudinal medical events ORM models."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, SoftDeleteMixin, TimestampMixin, new_uuid


class ClinicalRecord(Base, TimestampMixin, SoftDeleteMixin):
    """Clinical diagnosis, condition, allergy, or relevant medical history item."""

    __tablename__ = "clinical_records"
    __table_args__ = (Index("ix_clinical_user_type", "user_id", "record_type"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    record_type: Mapped[str] = mapped_column(String(64), nullable=False)  # diagnosis, allergy, history, family_history
    condition_name: Mapped[str] = mapped_column(String(160), nullable=False)
    icd10_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    diagnosis_status: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    onset_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    resolved_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_category: Mapped[str] = mapped_column(String(32), default="MEDICAL", nullable=False)
    clinician_or_institution: Mapped[str | None] = mapped_column(String(160), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class Medication(Base, TimestampMixin, SoftDeleteMixin):
    """Current and historical medications for clinical/alert context."""

    __tablename__ = "medications"
    __table_args__ = (Index("ix_medications_user_active", "user_id", "is_active"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    drug_class: Mapped[str | None] = mapped_column(String(120), nullable=True)  # e.g., statin, antihypertensive, metformin
    dose: Mapped[str | None] = mapped_column(String(64), nullable=True)
    frequency: Mapped[str | None] = mapped_column(String(64), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    indication: Mapped[str | None] = mapped_column(String(200), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class MedicalEvent(Base, TimestampMixin, SoftDeleteMixin):
    """Dated timeline annotations displayed on longitudinal charts."""

    __tablename__ = "medical_events"
    __table_args__ = (Index("ix_events_user_date", "user_id", "event_date"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    event_type: Mapped[str] = mapped_column(String(64), nullable=False)  # new_medication, new_diagnosis, medical_exam, device_change, illness, other
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    event_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
