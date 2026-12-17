"""Abdominal Volume Index (AVI) calculation module — Guerrero-Romero & Rodríguez-Morán (2003)."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_cm
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class AVIIndicator(BaseIndicator):
    """AVI = (2 * WC_cm^2 + 0.7 * (WC_cm - hip_cm)^2) / 1000 (in Liters)."""

    metadata = IndicatorMetadata(
        id="avi",
        name="Abdominal Volume Index (AVI)",
        name_fr="Indice de Volume Abdominal (AVI)",
        category="anthropometry",
        formula="AVI = (2 × waist_cm² + 0.7 × (waist_cm - hip_cm)²) / 1000",
        input_variables=["waist_circumference", "hip_circumference"],
        required_units={"waist_circumference": "cm", "hip_circumference": "cm"},
        output_unit="L",
        applicable_population="Adults; geometric estimate of total abdominal volume between symphysis of pubis and xiphoid appendix.",
        scientific_reference="Guerrero-Romero F, Rodríguez-Morán M. Abdominal volume index. An anthropometry-based index for estimation of obesity is strongly related to impaired glucose tolerance and type 2 diabetes mellitus. Arch Med Res. 2003;34(5):428-432. DOI: 10.1016/S0188-4409(03)00073-0.",
        reference_id="guerrero_avi_2003",
        validation_status="surrogate_validated",
        limitations=(
            "Geometric approximation assuming constant abdominal height; cannot separate visceral from subcutaneous adipose tissue. "
            "No universally accepted clinical cut-off across diverse ethnic groups."
        ),
        limitations_fr=(
            "Approximation géométrique ne séparant pas graisse viscérale et sous-cutanée. "
            "Pas de seuil clinique universel."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires waist circumference and hip circumference.",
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

        avi = (2.0 * (wc_cm ** 2) + 0.7 * ((wc_cm - hip_cm) ** 2)) / 1000.0
        obs_date = max([d for d in (wc_obs.observed_at, hip_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(avi, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={"waist_cm": round(wc_cm, 2), "hip_cm": round(hip_cm, 2)},
            observation_date=obs_date,
            explanation_en=f"AVI = (2 × {wc_cm:.1f}² + 0.7 × ({wc_cm:.1f} - {hip_cm:.1f})²) / 1000 = {avi:.2f} L.",
            explanation_fr=f"AVI = (2 × {wc_cm:.1f}² + 0,7 × ({wc_cm:.1f} - {hip_cm:.1f})²) / 1000 = {avi:.2f} L.",
            reference_id=self.metadata.reference_id,
        )
