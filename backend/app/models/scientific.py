"""Scientific indicator definitions, calculated results, references, and thresholds."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, new_uuid, utcnow


class IndicatorDefinition(Base, TimestampMixin):
    """Registry table documenting each calculated scientific indicator."""

    __tablename__ = "indicator_definitions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # e.g. 'bmi', 'whtr', 'bri', 'homa_ir'
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    formula: Mapped[str] = mapped_column(Text, nullable=False)
    input_variables: Mapped[list] = mapped_column(JSON, nullable=False)
    required_units: Mapped[dict] = mapped_column(JSON, nullable=False)
    output_unit: Mapped[str] = mapped_column(String(64), nullable=False)
    applicable_population: Mapped[str] = mapped_column(Text, nullable=False)
    scientific_reference: Mapped[str] = mapped_column(Text, nullable=False)
    validation_status: Mapped[str] = mapped_column(String(64), nullable=False)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)
    calculation_version: Mapped[str] = mapped_column(String(32), nullable=False)
    missing_data_requirements: Mapped[str] = mapped_column(Text, nullable=False)


class IndicatorResult(Base):
    """Persisted historical calculated indicator value with full audit trail of inputs."""

    __tablename__ = "indicator_results"
    __table_args__ = (
        Index("ix_ind_results_user_ind_date", "user_id", "indicator_id", "calculated_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    indicator_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    calculated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    observation_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    value: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="UNKNOWN", nullable=False)
    confidence: Mapped[str] = mapped_column(String(32), default="INSUFFICIENT_DATA", nullable=False)
    calculation_version: Mapped[str] = mapped_column(String(32), nullable=False)

    inputs_used: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    missing_inputs: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    warnings: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    reference_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)


class ScientificReference(Base, TimestampMixin):
    """Verifiable scientific literature and guideline registry."""

    __tablename__ = "scientific_references"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    indicator_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    reference_type: Mapped[str] = mapped_column(String(64), nullable=False)
    source_organization: Mapped[str] = mapped_column(String(160), nullable=False)
    publication_title: Mapped[str] = mapped_column(Text, nullable=False)
    authors: Mapped[str] = mapped_column(Text, nullable=False)
    publication_year: Mapped[int] = mapped_column(Integer, nullable=False)
    doi: Mapped[str | None] = mapped_column(String(128), nullable=True)
    pmid: Mapped[str | None] = mapped_column(String(32), nullable=True)
    url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    evidence_level: Mapped[str] = mapped_column(String(160), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), default="verified", nullable=False)
    last_verification_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    applicability_notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class ReferenceThreshold(Base, TimestampMixin):
    """Indicator-specific, population/sex/age-stratified threshold bands."""

    __tablename__ = "reference_thresholds"
    __table_args__ = (Index("ix_ref_thresh_indicator_sex", "indicator_id", "sex"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    reference_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("scientific_references.id", ondelete="CASCADE"), nullable=False, index=True
    )
    indicator_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    reference_category: Mapped[str] = mapped_column(String(64), nullable=False)

    lower_bound: Mapped[float | None] = mapped_column(Float, nullable=True)
    upper_bound: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)

    population: Mapped[str] = mapped_column(String(64), default="general_adult", nullable=False)
    sex: Mapped[str] = mapped_column(String(16), default="all", nullable=False)
    age_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    age_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    region: Mapped[str] = mapped_column(String(64), default="global", nullable=False)
    measurement_method: Mapped[str | None] = mapped_column(String(64), nullable=True)

    assigned_status: Mapped[str] = mapped_column(String(32), nullable=False)  # FAVORABLE, WATCH, ABNORMAL, CONCERNING, URGENT
    label_en: Mapped[str] = mapped_column(String(160), nullable=False)
    label_fr: Mapped[str] = mapped_column(String(160), nullable=False)
