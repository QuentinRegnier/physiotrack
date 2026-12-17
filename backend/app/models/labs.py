"""Laboratory results ORM model preserving raw submitted values, units, and fasting context."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, ProvenanceMixin, SoftDeleteMixin, TimestampMixin, new_uuid


class LaboratoryResult(Base, TimestampMixin, SoftDeleteMixin, ProvenanceMixin):
    """Individual dated laboratory assay result.

    Raw value and unit are always preserved verbatim.
    Unit normalization happens exclusively within the scientific calculation engine.
    """

    __tablename__ = "laboratory_results"
    __table_args__ = (
        Index("ix_labs_user_marker_date", "user_id", "marker_code", "collected_at"),
        Index("ix_labs_user_category_date", "user_id", "category", "collected_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    marker_code: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    marker_name: Mapped[str | None] = mapped_column(String(120), nullable=True)

    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)

    ref_lower: Mapped[float | None] = mapped_column(Float, nullable=True)
    ref_upper: Mapped[float | None] = mapped_column(Float, nullable=True)
    ref_text: Mapped[str | None] = mapped_column(String(120), nullable=True)

    laboratory_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    fasting_status: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    methodology: Mapped[str | None] = mapped_column(String(160), nullable=True)
    sample_quality: Mapped[str | None] = mapped_column(String(64), default="acceptable", nullable=True)
