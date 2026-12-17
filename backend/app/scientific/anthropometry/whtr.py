"""Waist-to-Height Ratio (WHtR) calculation module."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_cm
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class WHtRIndicator(BaseIndicator):
    """WHtR = waist_cm / height_cm (Ashwell et al. 2012; NICE NG246)."""

    metadata = IndicatorMetadata(
        id="whtr",
        name="Waist-to-Height Ratio (WHtR)",
        name_fr="Rapport Tour de Taille / Taille (WHtR)",
        category="anthropometry",
        formula="WHtR = waist_cm / height_cm",
        input_variables=["waist_circumference", "height"],
        required_units={"waist_circumference": "cm", "height": "cm"},
        output_unit="ratio",
        applicable_population="Adults across sexes and major ethnic groups (screening threshold 0.50).",
        scientific_reference="Ashwell M, Gunn P, Gibson S. Obes Rev. 2012;13(3):275-286. DOI: 10.1111/j.1467-789X.2011.00952.x; NICE Guideline NG246.",
        reference_id="ashwell_whtr_2012",
        validation_status="validated",
        limitations=(
            "Sensitive to waist measurement site protocol (WHO midpoint vs iliac crest). "
            "Surrogate of central adiposity; does not directly quantify visceral vs subcutaneous depots."
        ),
        limitations_fr=(
            "Sensible au site anatomique de mesure du tour de taille. "
            "Indicateur indirect de l'adiposité centrale ne séparant pas la graisse viscérale de la sous-cutanée."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires positive waist circumference and standing height.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        wc_obs = ctx.get_obs("waist_circumference")
        h_obs = ctx.get_obs("height")
        missing = []
        if wc_obs is None:
            missing.append("waist_circumference")
        if h_obs is None:
            missing.append("height")
        if missing:
            return self._not_calculable(missing)

        try:
            wc_cm = convert_length_to_cm(wc_obs.value, wc_obs.unit)
            h_cm = convert_length_to_cm(h_obs.value, h_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if wc_cm <= 0 or h_cm <= 0:
            return self._not_calculable([], warnings=["Waist circumference and height must be positive."])

        whtr = wc_cm / h_cm
        obs_date = max([d for d in (wc_obs.observed_at, h_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(whtr, 4),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={"waist_cm": round(wc_cm, 2), "height_cm": round(h_cm, 2)},
            observation_date=obs_date,
            explanation_en=f"Calculated as {wc_cm:.1f} cm / {h_cm:.1f} cm = {whtr:.3f}.",
            explanation_fr=f"Calculé comme {wc_cm:.1f} cm / {h_cm:.1f} cm = {whtr:.3f}.",
            reference_id=self.metadata.reference_id,
        )
