"""Pydantic v2 schemas for measurements, body composition, labs, and clinical records."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class MeasurementCreate(BaseModel):
    measurement_type: str = Field(min_length=1, max_length=64)
    custom_label: str | None = Field(default=None, max_length=120)
    value: float
    unit: str = Field(min_length=1, max_length=32)
    measured_at: datetime
    source_category: str = Field(default="PERSONAL")
    measurement_method: str | None = None
    device_or_lab: str | None = None
    conditions: str | None = None
    origin_kind: str = Field(default="direct_measurement")
    quality_flag: str | None = Field(default="verified")
    quality_notes: str | None = None
    notes: str | None = None


class MeasurementUpdate(BaseModel):
    value: float | None = None
    unit: str | None = None
    measured_at: datetime | None = None
    source_category: str | None = None
    measurement_method: str | None = None
    device_or_lab: str | None = None
    conditions: str | None = None
    quality_flag: str | None = None
    notes: str | None = None


class MeasurementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    measurement_type: str
    custom_label: str | None
    value: float
    unit: str
    measured_at: datetime
    source_category: str
    measurement_method: str | None
    device_or_lab: str | None
    conditions: str | None
    origin_kind: str
    quality_flag: str | None
    quality_notes: str | None
    notes: str | None
    created_at: datetime


class BodyCompositionCreate(BaseModel):
    measured_at: datetime
    method_type: str = Field(default="renpho_morphoscan_base")
    origin_kind: str = Field(default="device_estimate")
    source_category: str = Field(default="DEVICE")
    device_or_lab: str | None = None
    conditions: str | None = None
    quality_flag: str | None = Field(default="verified")
    notes: str | None = None

    total_body_mass_kg: float | None = Field(default=None, gt=0)
    body_fat_percentage: float | None = Field(default=None, gt=0, lt=90)
    fat_mass_kg: float | None = Field(default=None, gt=0)
    fat_free_mass_kg: float | None = Field(default=None, gt=0)
    lean_mass_kg: float | None = Field(default=None, gt=0)
    skeletal_muscle_mass_kg: float | None = Field(default=None, gt=0)
    appendicular_lean_mass_kg: float | None = Field(default=None, gt=0)
    visceral_adipose_estimate: float | None = None
    visceral_adipose_unit: str | None = None
    subcutaneous_fat_estimate: float | None = None
    subcutaneous_fat_unit: str | None = None
    total_body_water_kg: float | None = None
    total_body_water_pct: float | None = None
    intracellular_water_kg: float | None = None
    extracellular_water_kg: float | None = None
    bone_mass_kg: float | None = None
    phase_angle_deg: float | None = None
    segmental_muscle: dict[str, Any] | None = None
    segmental_fat: dict[str, Any] | None = None
    proprietary_scores: dict[str, Any] | None = None


class BodyCompositionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    measured_at: datetime
    method_type: str
    origin_kind: str
    source_category: str
    device_or_lab: str | None
    conditions: str | None
    quality_flag: str | None
    notes: str | None
    total_body_mass_kg: float | None
    body_fat_percentage: float | None
    fat_mass_kg: float | None
    fat_free_mass_kg: float | None
    lean_mass_kg: float | None
    skeletal_muscle_mass_kg: float | None
    appendicular_lean_mass_kg: float | None
    visceral_adipose_estimate: float | None
    visceral_adipose_unit: str | None
    subcutaneous_fat_estimate: float | None
    subcutaneous_fat_unit: str | None
    total_body_water_kg: float | None
    total_body_water_pct: float | None
    intracellular_water_kg: float | None
    extracellular_water_kg: float | None
    bone_mass_kg: float | None
    phase_angle_deg: float | None
    segmental_muscle: dict[str, Any] | None
    segmental_fat: dict[str, Any] | None
    proprietary_scores: dict[str, Any] | None
    created_at: datetime


class LabResultCreate(BaseModel):
    category: str = Field(min_length=1, max_length=64)
    marker_code: str = Field(min_length=1, max_length=64)
    marker_name: str | None = None
    value: float
    unit: str = Field(min_length=1, max_length=32)
    ref_lower: float | None = None
    ref_upper: float | None = None
    ref_text: str | None = None
    laboratory_name: str | None = None
    collected_at: datetime
    fasting_status: str = Field(default="not_provided")
    methodology: str | None = None
    sample_quality: str | None = Field(default="acceptable")
    source_category: str = Field(default="MEDICAL")
    notes: str | None = None


class LabResultUpdate(BaseModel):
    value: float | None = None
    unit: str | None = None
    ref_lower: float | None = None
    ref_upper: float | None = None
    ref_text: str | None = None
    laboratory_name: str | None = None
    collected_at: datetime | None = None
    fasting_status: str | None = None
    methodology: str | None = None
    sample_quality: str | None = None
    notes: str | None = None


class LabResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    category: str
    marker_code: str
    marker_name: str | None
    value: float
    unit: str
    ref_lower: float | None
    ref_upper: float | None
    ref_text: str | None
    laboratory_name: str | None
    collected_at: datetime
    fasting_status: str
    methodology: str | None
    sample_quality: str | None
    source_category: str
    notes: str | None
    created_at: datetime


class ClinicalRecordCreate(BaseModel):
    record_type: str = Field(default="diagnosis")
    condition_name: str = Field(min_length=1, max_length=160)
    icd10_code: str | None = None
    diagnosis_status: str = Field(default="not_provided")
    onset_date: date | None = None
    resolved_date: date | None = None
    source_category: str = Field(default="MEDICAL")
    clinician_or_institution: str | None = None
    notes: str | None = None


class ClinicalRecordUpdate(BaseModel):
    condition_name: str | None = None
    diagnosis_status: str | None = None
    onset_date: date | None = None
    resolved_date: date | None = None
    clinician_or_institution: str | None = None
    notes: str | None = None


class ClinicalRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    record_type: str
    condition_name: str
    icd10_code: str | None
    diagnosis_status: str
    onset_date: date | None
    resolved_date: date | None
    source_category: str
    clinician_or_institution: str | None
    notes: str | None
    created_at: datetime


class MedicationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    drug_class: str | None = None
    dose: str | None = None
    frequency: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool = True
    indication: str | None = None
    notes: str | None = None


class MedicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    drug_class: str | None
    dose: str | None
    frequency: str | None
    start_date: date | None
    end_date: date | None
    is_active: bool
    indication: str | None
    notes: str | None
    created_at: datetime


class MedicalEventCreate(BaseModel):
    event_type: str = Field(default="other")
    title: str = Field(min_length=1, max_length=160)
    event_date: datetime
    description: str | None = None


class MedicalEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    event_type: str
    title: str
    event_date: datetime
    description: str | None
    created_at: datetime
