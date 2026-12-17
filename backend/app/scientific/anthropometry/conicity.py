"""Conicity Index (CI) calculation module — Valdez (1991)."""

from __future__ import annotations

import math

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_m, convert_mass_to_kg
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class ConicityIndexIndicator(BaseIndicator):
    """CI = waist_m / (0.109 * sqrt(weight_kg / height_m)) (Valdez 1991)."""

    metadata = IndicatorMetadata(
        id="conicity_index",
        name="Conicity Index (CI)",
        name_fr="Indice de Conicité (CI)",
        category="anthropometry",
        formula="CI = waist_m / (0.109 × sqrt(weight_kg / height_m))",
        input_variables=["waist_circumference", "weight", "height"],
        required_units={"waist_circumference": "m", "weight": "kg", "height": "m"},
        output_unit="index",
        applicable_population="Adults; theoretical geometric range ~1.00 (cylinder) to ~1.73 (double cone).",
        scientific_reference="Valdez R. A simple model-based index of abdominal adiposity. J Clin Epidemiol. 1991;44(9):955-956. DOI: 10.1016/0895-4356(91)90059-i.",
        reference_id="valdez_ci_1991",
        validation_status="validated",
        limitations=(
            "Assumes average human body density of 1050 kg/m³ (giving constant 0.109). "
            "No single universal clinical diagnostic threshold; thresholds are population-dependent."
        ),
        limitations_fr=(
            "Suppose une densité corporelle moyenne de 1050 kg/m³ (constante 0,109). "
            "Pas de seuil diagnostique universel ; seuils dépendants de la population."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires waist circumference, weight, and standing height.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        wc_obs = ctx.get_obs("waist_circumference")
        w_obs = ctx.get_obs("weight")
        h_obs = ctx.get_obs("height")
        missing = [
            name
            for name, obs in [
                ("waist_circumference", wc_obs),
                ("weight", w_obs),
                ("height", h_obs),
            ]
            if obs is None
        ]
        if missing:
            return self._not_calculable(missing)

        try:
            wc_m = convert_length_to_m(wc_obs.value, wc_obs.unit)
            w_kg = convert_mass_to_kg(w_obs.value, w_obs.unit)
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if wc_m <= 0 or w_kg <= 0 or h_m <= 0:
            return self._not_calculable([], warnings=["Inputs must be positive."])

        ci = wc_m / (0.109 * math.sqrt(w_kg / h_m))
        obs_date = max(
            [d for d in (wc_obs.observed_at, w_obs.observed_at, h_obs.observed_at) if d is not None],
            default=None,
        )
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(ci, 4),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={
                "waist_m": round(wc_m, 4),
                "weight_kg": round(w_kg, 2),
                "height_m": round(h_m, 4),
            },
            observation_date=obs_date,
            explanation_en=f"CI = {wc_m:.4f} / (0.109 × sqrt({w_kg:.2f} / {h_m:.3f})) = {ci:.3f}.",
            explanation_fr=f"CI = {wc_m:.4f} / (0,109 × sqrt({w_kg:.2f} / {h_m:.3f})) = {ci:.3f}.",
            reference_id=self.metadata.reference_id,
        )
