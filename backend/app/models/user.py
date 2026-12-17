"""User, Personal Profile, Profile History, and User Settings ORM models."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import JSON, Boolean, Date, DateTime, Float, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, new_uuid, utcnow


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    gdpr_consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    profile: Mapped[UserProfile | None] = relationship(
        "UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    settings: Mapped[UserSettings | None] = relationship(
        "UserSettings", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class UserProfile(Base, TimestampMixin):
    """Personal profile separating biological sex for equations from optional gender identity."""

    __tablename__ = "user_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )

    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    biological_sex: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    gender_identity: Mapped[str | None] = mapped_column(String(64), nullable=True)
    height_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    ethnicity_reference: Mapped[str] = mapped_column(String(64), default="not_provided", nullable=False)
    country_code: Mapped[str | None] = mapped_column(String(8), nullable=True)
    european_risk_region: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)

    smoking_status: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    family_cvd_history: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    family_metabolic_history: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)

    hypertension_status: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    diabetes_status: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    sleep_apnea_status: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)
    prior_cvd_status: Mapped[str] = mapped_column(String(32), default="not_provided", nullable=False)

    allergies: Mapped[str | None] = mapped_column(Text, nullable=True)
    medical_history_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped[User] = relationship("User", back_populates="profile")


class UserProfileHistory(Base):
    """Immutable snapshots whenever a user updates their personal profile."""

    __tablename__ = "user_profile_history"
    __table_args__ = (Index("ix_profile_history_user_time", "user_id", "recorded_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    snapshot: Mapped[dict] = mapped_column(JSON, nullable=False)


class UserSettings(Base, TimestampMixin):
    """User preferences for locale, units, reference population, and privacy controls."""

    __tablename__ = "user_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    language: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    unit_system: Mapped[str] = mapped_column(String(16), default="metric", nullable=False)
    date_format: Mapped[str] = mapped_column(String(32), default="YYYY-MM-DD", nullable=False)
    reference_population: Mapped[str] = mapped_column(String(64), default="european_general", nullable=False)
    preferred_lipid_unit: Mapped[str] = mapped_column(String(16), default="mmol/L", nullable=False)
    preferred_glucose_unit: Mapped[str] = mapped_column(String(16), default="mmol/L", nullable=False)
    notifications_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    device_profiles: Mapped[dict | None] = mapped_column(JSON, default=dict, nullable=True)

    user: Mapped[User] = relationship("User", back_populates="settings")
