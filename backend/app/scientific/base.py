"""Base abstractions for modular, transparent scientific indicator calculations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from app.core.constants import ConfidenceLevel, UniversalStatus


@dataclass(frozen=True)
class IndicatorMetadata:
    """Complete scientific provenance and applicability metadata for an indicator."""

    id: str
    name: str
    name_fr: str
    category: str  # anthropometry, body_composition, metabolic, cardiovascular
    formula: str
    input_variables: list[str]
    required_units: dict[str, str]
    output_unit: str
    applicable_population: str
    scientific_reference: str
    reference_id: str
    validation_status: str  # validated, surrogate_validated, pending_validation
    limitations: str
    limitations_fr: str
    calculation_version: str
    missing_data_requirements: str


@dataclass
class ObservationValue:
    """Single dated physiological observation with unit and provenance."""

    value: float
    unit: str
    observed_at: datetime | None = None
    source_category: str = "PERSONAL"
    method: str | None = None
    fasting_status: str = "not_provided"
    origin_kind: str = "direct_measurement"


@dataclass
class CalculationContext:
    """Complete physiological input bundle passed to scientific indicator modules.

    All fields are optional; missing values remain None and are never replaced by 0.
    """

    age_years: float | None = None
    biological_sex: str = "not_provided"  # male, female, intersex, not_provided, unknown
    smoking_status: str = "not_provided"
    european_risk_region: str = "not_provided"
    diabetes_status: str = "not_provided"
    prior_cvd_status: str = "not_provided"
    country_code: str | None = None

    # Dated observations mapped by canonical key
    # Anthropometry: weight, height, waist_circumference, hip_circumference, ...
    # Vitals: systolic_bp, diastolic_bp, resting_heart_rate, vo2max
    # Body comp: body_fat_percentage, fat_mass, fat_free_mass, lean_mass, skeletal_muscle_mass, appendicular_lean_mass
    # Labs: fasting_glucose, hba1c, fasting_insulin, total_cholesterol, ldl_cholesterol, hdl_cholesterol, triglycerides, apob, lipoprotein_a, ...
    observations: dict[str, ObservationValue] = field(default_factory=dict)

    def get_obs(self, key: str) -> ObservationValue | None:
        return self.observations.get(key)


@dataclass
class IndicatorCalculationOutput:
    """Transparent calculation output returned by every indicator module."""

    indicator_id: str
    metadata: IndicatorMetadata
    value: float | None
    unit: str
    calculable: bool
    status: str = UniversalStatus.UNKNOWN.value
    confidence: str = ConfidenceLevel.INSUFFICIENT_DATA.value
    inputs_used: dict[str, Any] = field(default_factory=dict)
    missing_inputs: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    observation_date: datetime | None = None
    explanation_en: str = ""
    explanation_fr: str = ""
    reference_id: str | None = None


class BaseIndicator(ABC):
    """Abstract base class implemented by every independent scientific indicator."""

    metadata: IndicatorMetadata

    @abstractmethod
    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        """Compute the indicator safely, returning structured missing/warning diagnostics."""

    def _not_calculable(
        self,
        missing: list[str],
        warnings: list[str] | None = None,
        explanation_en: str = "",
        explanation_fr: str = "",
    ) -> IndicatorCalculationOutput:
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=None,
            unit=self.metadata.output_unit,
            calculable=False,
            status=UniversalStatus.UNKNOWN.value,
            confidence=ConfidenceLevel.INSUFFICIENT_DATA.value,
            missing_inputs=missing,
            warnings=warnings or [],
            explanation_en=explanation_en
            or f"Cannot calculate {self.metadata.name}: missing {', '.join(missing)}.",
            explanation_fr=explanation_fr
            or f"Impossible de calculer {self.metadata.name_fr} : données manquantes ({', '.join(missing)}).",
            reference_id=self.metadata.reference_id,
        )
