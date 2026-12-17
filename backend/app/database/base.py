"""SQLAlchemy 2 declarative base and shared model mixins."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    """Base ORM class for all PhysioTrack tables."""


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class SoftDeleteMixin:
    """Supports auditable, recoverable deletions for medical observations."""

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ProvenanceMixin:
    """Mandatory data provenance columns shared across observational records."""

    source_category: Mapped[str] = mapped_column(String(32), default="PERSONAL", nullable=False)
    measurement_method: Mapped[str | None] = mapped_column(String(120), nullable=True)
    device_or_lab: Mapped[str | None] = mapped_column(String(160), nullable=True)
    conditions: Mapped[str | None] = mapped_column(String(255), nullable=True)
    quality_flag: Mapped[str | None] = mapped_column(String(64), default="verified", nullable=True)
    quality_notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
