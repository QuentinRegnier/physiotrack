"""Waist-to-Hip Ratio (WHR) calculation module."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_cm
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class WHRIndicator(BaseIndicator):
    """WHR = waist_cm / hip_cm (WHO Expert Consultation 2008)."""

    metadata = IndicatorMetadata(
        id="whr",
        name="Waist-to-Hip Ratio (WHR)",
        name_fr="Rapport Tour de Taille / Tour de Hanches (WHR)",
        category="anthropometry",
        formula="WHR = waist_cm / hip_cm",
        input_variables=["waist_circumference", "hip_circumference"],
        required_units={"waist_circumference": "cm", "hip_circumference": "cm"},
        output_unit="ratio",
        applicable_population="Adults >= 18 years; sex-specific WHO metabolic risk thresholds (men >= 0.90, women >= 0.85).",
        scientific_reference="WHO Expert Consultation. Waist Circumference and Waist-Hip Ratio: Report of a WHO Expert Consultation, Geneva, 2008 (published 2011).",
        reference_id="who_whr_2008",
        validation_status="validated",
        limitations=(
            "A simultaneous reduction in both waist and hip circumference can leave WHR unchanged despite "
            "substantial fat loss. Thresholds are sex-specific and not validated for all biological sex categories."
        ),
        limitations_fr=(
            "Une diminution simultanée du tour de taille et du tour de hanches peut laisser le WHR stable malgré une perte de masse grasse."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires positive waist and hip circumferences.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        wc_obs = ctx.get_obs("waist_circumference")
        hip_obs = ctx.get_obs("hip_circumference")
        missing = []
        if wc_obs is None:
            missing.append("waist_circumference")
        if hip_obs is None:
            missing.append("hip_circumference")
        if missing:
            return self._not_calculable(missing)

        try:
            wc_cm = convert_length_to_cm(wc_obs.value, wc_obs.unit)
            hip_cm = convert_length_to_cm(hip_obs.value, hip_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if wc_cm <= 0 or hip_cm <= 0:
            return self._not_calculable([], warnings=["Waist and hip circumferences must be positive."])

        whr = wc_cm / hip_cm
        obs_date = max([d for d in (wc_obs.observed_at, hip_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(whr, 4),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={"waist_cm": round(wc_cm, 2), "hip_cm": round(hip_cm, 2)},
            observation_date=obs_date,
            explanation_en=f"Calculated as {wc_cm:.1f} cm / {hip_cm:.1f} cm = {whr:.3f}.",
            explanation_fr=f"Calculé comme {wc_cm:.1f} cm / {hip_cm:.1f} cm = {whr:.3f}.",
            reference_id=self.metadata.reference_id,
        )
