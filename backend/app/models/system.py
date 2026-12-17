"""Assessment snapshots, optimization results, data imports, and audit logs."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, new_uuid, utcnow


class Assessment(Base):
    """Full point-in-time physiological risk & data-quality assessment snapshot."""

    __tablename__ = "assessments"
    __table_args__ = (Index("ix_assessments_user_time", "user_id", "assessed_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    overall_status: Mapped[str] = mapped_column(String(32), default="UNKNOWN", nullable=False)
    overall_confidence: Mapped[str] = mapped_column(String(32), default="INSUFFICIENT_DATA", nullable=False)

    indicator_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    individual_findings: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    combined_findings: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    data_quality_report: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    missing_priority_data: Mapped[list] = mapped_column(JSON, default=list, nullable=False)


class OptimizationResult(Base):
    """Persisted multi-objective personalized target optimization result."""

    __tablename__ = "optimization_results"
    __table_args__ = (Index("ix_optimization_user_time", "user_id", "computed_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)  # feasible, insufficient_data, constrained
    confidence_level: Mapped[str] = mapped_column(String(32), nullable=False)
    summary_message_en: Mapped[str] = mapped_column(Text, nullable=False)
    summary_message_fr: Mapped[str] = mapped_column(Text, nullable=False)

    current_state_vector: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    weight_range: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    body_composition_targets: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    pareto_frontier: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    forbes_projection: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    uncertainty_analysis: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    missing_inputs: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    limitations: Mapped[list] = mapped_column(JSON, default=list, nullable=False)


class ImportJob(Base):
    """Tracks CSV/JSON/device imports with verification audit metadata."""

    __tablename__ = "imports"
    __table_args__ = (Index("ix_imports_user_time", "user_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    format_type: Mapped[str] = mapped_column(String(32), nullable=False)  # csv, json, renpho_csv
    filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="committed", nullable=False)
    records_imported: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_skipped: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    warnings: Mapped[list] = mapped_column(JSON, default=list, nullable=False)


class AuditLog(Base):
    """Privacy & security audit log for sensitive data operations."""

    __tablename__ = "audit_logs"
    __table_args__ = (Index("ix_audit_user_time", "user_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    action: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)
