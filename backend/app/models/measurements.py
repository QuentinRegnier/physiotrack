"""Anthropometric, cardiovascular, and body-composition observation models."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, ProvenanceMixin, SoftDeleteMixin, TimestampMixin, new_uuid


class Measurement(Base, TimestampMixin, SoftDeleteMixin, ProvenanceMixin):
    """Individual dated anthropometric or cardiovascular observation.

    Never overwrites historical records. Raw value and unit are preserved verbatim.
    """

    __tablename__ = "measurements"
    __table_args__ = (
        Index("ix_measurements_user_type_date", "user_id", "measurement_type", "measured_at"),
        Index("ix_measurements_user_date", "user_id", "measured_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    measurement_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    custom_label: Mapped[str | None] = mapped_column(String(120), nullable=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    origin_kind: Mapped[str] = mapped_column(
        String(32), default="direct_measurement", nullable=False
    )


class BodyCompositionMeasurement(Base, TimestampMixin, SoftDeleteMixin, ProvenanceMixin):
    """Structured body-composition assessment preserving method/device origin.

    Supports RENPHO MorphoScan Base, other BIA scales, DXA, MRI, CT, ADP, skinfolds, ultrasound.
    Nullable columns allow partial device outputs without fabricating values.
    """

    __tablename__ = "body_composition_measurements"
    __table_args__ = (
        Index("ix_body_comp_user_date", "user_id", "measured_at"),
        Index("ix_body_comp_user_method", "user_id", "method_type"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)

    method_type: Mapped[str] = mapped_column(String(64), default="unknown", nullable=False)
    origin_kind: Mapped[str] = mapped_column(String(32), default="device_estimate", nullable=False)

    # Core mass & adiposity metrics (all optional; never substituted with 0)
    total_body_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    body_fat_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    fat_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    fat_free_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    lean_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    skeletal_muscle_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    appendicular_lean_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Regional / compartment estimates
    visceral_adipose_estimate: Mapped[float | None] = mapped_column(Float, nullable=True)
    visceral_adipose_unit: Mapped[str | None] = mapped_column(String(32), nullable=True)
    subcutaneous_fat_estimate: Mapped[float | None] = mapped_column(Float, nullable=True)
    subcutaneous_fat_unit: Mapped[str | None] = mapped_column(String(32), nullable=True)

    # Water, bone, bioelectrical
    total_body_water_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_body_water_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    intracellular_water_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    extracellular_water_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    bone_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    phase_angle_deg: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Segmental & device-proprietary structured payloads (kept strictly distinct)
    segmental_muscle: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    segmental_fat: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    proprietary_scores: Mapped[dict | None] = mapped_column(JSON, nullable=True)
