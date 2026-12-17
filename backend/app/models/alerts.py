"""Alert rules, active/historical alerts, and finite state machine transitions."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, new_uuid, utcnow


class AlertRule(Base, TimestampMixin):
    """Documented individual, combined, or urgent alert rule definition."""

    __tablename__ = "alert_rules"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    rule_type: Mapped[str] = mapped_column(String(32), nullable=False)  # individual, combined, urgent
    required_variables: Mapped[list] = mapped_column(JSON, nullable=False)
    conditions: Mapped[dict] = mapped_column(JSON, nullable=False)
    threshold_source: Mapped[str] = mapped_column(String(255), nullable=False)
    population: Mapped[str] = mapped_column(String(200), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)  # WATCH, ABNORMAL, CONCERNING, URGENT
    alert_message_en: Mapped[str] = mapped_column(Text, nullable=False)
    alert_message_fr: Mapped[str] = mapped_column(Text, nullable=False)
    explanation_en: Mapped[str] = mapped_column(Text, nullable=False)
    explanation_fr: Mapped[str] = mapped_column(Text, nullable=False)
    scientific_reference: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_level: Mapped[str] = mapped_column(String(160), nullable=False)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)
    date_introduced: Mapped[date] = mapped_column(Date, nullable=False)
    rule_version: Mapped[str] = mapped_column(String(32), nullable=False)


class Alert(Base, TimestampMixin):
    """Stateful alert entity managed by the finite state machine.

    Alerts never vanish merely because a newer value is missing.
    """

    __tablename__ = "alerts"
    __table_args__ = (
        Index("ix_alerts_user_state", "user_id", "state"),
        Index("ix_alerts_user_key", "user_id", "alert_key"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    rule_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    alert_key: Mapped[str] = mapped_column(String(120), nullable=False)  # e.g. 'ind:whtr' or 'comb:cardiometabolic_cluster'
    alert_type: Mapped[str] = mapped_column(String(32), nullable=False)  # individual, combined, urgent

    state: Mapped[str] = mapped_column(String(32), default="UNKNOWN", nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(32), default="WATCH", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)

    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_fr: Mapped[str] = mapped_column(String(200), nullable=False)
    message_en: Mapped[str] = mapped_column(Text, nullable=False)
    message_fr: Mapped[str] = mapped_column(Text, nullable=False)
    explanation_en: Mapped[str] = mapped_column(Text, nullable=False)
    explanation_fr: Mapped[str] = mapped_column(Text, nullable=False)

    triggered_variables: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    thresholds_used: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    scientific_reference: Mapped[str] = mapped_column(Text, nullable=False)
    classification_type: Mapped[str] = mapped_column(String(64), default="risk_association", nullable=False)

    first_detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_confirmed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    confirmation_count: Mapped[int] = mapped_column(default=1, nullable=False)

    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    acknowledged_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolution_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)


class AlertTransition(Base):
    """Immutable audit log of every FSM transition for an alert."""

    __tablename__ = "alert_transitions"
    __table_args__ = (Index("ix_alert_trans_alert_time", "alert_id", "transitioned_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    alert_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("alerts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    from_state: Mapped[str] = mapped_column(String(32), nullable=False)
    to_state: Mapped[str] = mapped_column(String(32), nullable=False)
    transitioned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    trigger_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    data_quality_note: Mapped[str | None] = mapped_column(String(300), nullable=True)
