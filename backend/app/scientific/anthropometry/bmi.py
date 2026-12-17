"""Body Mass Index (BMI) calculation module."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_m, convert_mass_to_kg
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class BMIIndicator(BaseIndicator):
    """BMI = weight_kg / height_m^2 (Quetelet index; WHO classification)."""

    metadata = IndicatorMetadata(
        id="bmi",
        name="Body Mass Index (BMI)",
        name_fr="Indice de Masse Corporelle (IMC)",
        category="anthropometry",
        formula="BMI = weight_kg / (height_m ^ 2)",
        input_variables=["weight", "height"],
        required_units={"weight": "kg", "height": "m"},
        output_unit="kg/m²",
        applicable_population="Adults >= 18 years; ethnicity-adjusted cut-offs exist for Asian populations.",
        scientific_reference="WHO Technical Report Series 894 (2000); WHO Expert Consultation, Lancet 2004;363:157-163.",
        reference_id="who_bmi_2000",
        validation_status="validated",
        limitations=(
            "BMI does not distinguish fat mass from lean/skeletal muscle mass, nor does it capture "
            "visceral vs subcutaneous fat distribution. Muscular individuals may have elevated BMI with low adiposity."
        ),
        limitations_fr=(
            "L'IMC ne distingue pas la masse grasse de la masse maigre/musculaire et ne reflète pas "
            "la répartition viscérale ou sous-cutanée des graisses."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires positive body weight and standing height.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        w_obs = ctx.get_obs("weight")
        h_obs = ctx.get_obs("height")
        missing = []
        if w_obs is None:
            missing.append("weight")
        if h_obs is None:
            missing.append("height")
        if missing:
            return self._not_calculable(missing)

        try:
            w_kg = convert_mass_to_kg(w_obs.value, w_obs.unit)
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if w_kg <= 0 or h_m <= 0:
            return self._not_calculable([], warnings=["Weight and height must be strictly positive."])

        bmi = w_kg / (h_m ** 2)
        obs_date = max([d for d in (w_obs.observed_at, h_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(bmi, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={
                "weight_kg": round(w_kg, 2),
                "height_m": round(h_m, 4),
            },
            observation_date=obs_date,
            explanation_en=f"Calculated as {w_kg:.2f} kg / ({h_m:.3f} m)² = {bmi:.2f} kg/m².",
            explanation_fr=f"Calculé comme {w_kg:.2f} kg / ({h_m:.3f} m)² = {bmi:.2f} kg/m².",
            reference_id=self.metadata.reference_id,
        )
