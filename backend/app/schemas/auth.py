"""Pydantic v2 schemas for authentication, user accounts, profile, and settings."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=160)
    language: str = Field(default="en", pattern="^(en|fr)$")
    gdpr_consent: bool = Field(default=True)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str | None
    is_active: bool
    gdpr_consent_at: datetime | None
    created_at: datetime


class UserUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, max_length=160)
    current_password: str | None = None
    new_password: str | None = Field(default=None, min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserSettingsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    language: str
    unit_system: str
    date_format: str
    reference_population: str
    preferred_lipid_unit: str
    preferred_glucose_unit: str
    notifications_enabled: bool
    device_profiles: dict[str, Any] | None = None


class UserSettingsUpdate(BaseModel):
    language: str | None = Field(default=None, pattern="^(en|fr)$")
    unit_system: str | None = Field(default=None, pattern="^(metric|imperial)$")
    date_format: str | None = Field(default=None, max_length=32)
    reference_population: str | None = Field(default=None, max_length=64)
    preferred_lipid_unit: str | None = Field(default=None, pattern="^(mmol/L|mg/dL)$")
    preferred_glucose_unit: str | None = Field(default=None, pattern="^(mmol/L|mg/dL)$")
    notifications_enabled: bool | None = None
    device_profiles: dict[str, Any] | None = None


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    date_of_birth: date | None
    biological_sex: str
    gender_identity: str | None
    height_cm: float | None
    ethnicity_reference: str
    country_code: str | None
    european_risk_region: str
    smoking_status: str
    family_cvd_history: str
    family_metabolic_history: str
    hypertension_status: str
    diabetes_status: str
    sleep_apnea_status: str
    prior_cvd_status: str
    allergies: str | None
    medical_history_summary: str | None
    notes: str | None
    updated_at: datetime | None = None


class ProfileUpdate(BaseModel):
    date_of_birth: date | None = None
    biological_sex: str | None = None
    gender_identity: str | None = Field(default=None, max_length=64)
    height_cm: float | None = Field(default=None, gt=50, lt=280)
    ethnicity_reference: str | None = None
    country_code: str | None = Field(default=None, max_length=8)
    european_risk_region: str | None = None
    smoking_status: str | None = None
    family_cvd_history: str | None = None
    family_metabolic_history: str | None = None
    hypertension_status: str | None = None
    diabetes_status: str | None = None
    sleep_apnea_status: str | None = None
    prior_cvd_status: str | None = None
    allergies: str | None = None
    medical_history_summary: str | None = None
    notes: str | None = None


class ProfileHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    recorded_at: datetime
    snapshot: dict[str, Any]
