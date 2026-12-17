"""Relative Fat Mass (RFM) calculation module — Woolcott & Bergman (2018)."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_m
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class RFMIndicator(BaseIndicator):
    """Sex-specific Relative Fat Mass (Woolcott & Bergman 2018):
    Male:   RFM = 64 - (20 * (height / waist))
    Female: RFM = 76 - (20 * (height / waist))
    """

    metadata = IndicatorMetadata(
        id="rfm",
        name="Relative Fat Mass (RFM)",
        name_fr="Masse Grasse Relative (RFM)",
        category="anthropometry",
        formula="Male: 64 - 20 × (height / waist); Female: 76 - 20 × (height / waist)",
        input_variables=["height", "waist_circumference", "biological_sex"],
        required_units={"height": "m", "waist_circumference": "m"},
        output_unit="%",
        applicable_population="Adults >= 20 years with male or female biological sex (NHANES DXA validation cohort).",
        scientific_reference="Woolcott OO, Bergman RN. Relative fat mass (RFM) as a new estimator of whole-body fat percentage — A horizontal study in American adult individuals. Sci Rep. 2018;8:10980. DOI: 10.1038/s41598-018-29362-1.",
        reference_id="woolcott_rfm_2018",
        validation_status="validated",
        limitations=(
            "Sex-specific equation validated only for binary biological sex categories (male/female) in adults >= 20 years. "
            "Estimates whole-body fat percentage from height and waist alone; not equivalent to DXA."
        ),
        limitations_fr=(
            "Équation spécifique au sexe biologique (masculin/féminin) validée chez l'adulte >= 20 ans. "
            "Estimation anthropométrique non équivalente à la DXA."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires standing height, waist circumference, and biological sex (male or female).",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        h_obs = ctx.get_obs("height")
        wc_obs = ctx.get_obs("waist_circumference")
        missing = []
        if h_obs is None:
            missing.append("height")
        if wc_obs is None:
            missing.append("waist_circumference")
        if ctx.biological_sex not in {"male", "female"}:
            missing.append("biological_sex (male/female)")
        if missing:
            return self._not_calculable(
                missing,
                warnings=(
                    ["RFM equation is validated only for male and female biological sex categories."]
                    if ctx.biological_sex not in {"male", "female", "not_provided"}
                    else []
                ),
            )

        try:
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
            wc_m = convert_length_to_m(wc_obs.value, wc_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if h_m <= 0 or wc_m <= 0:
            return self._not_calculable([], warnings=["Height and waist circumference must be positive."])

        warnings = []
        if ctx.age_years is not None and ctx.age_years < 20:
            warnings.append("RFM adult equation is validated for ages >= 20 years (RFMp exists for youth).")

        sex_offset = 0.0 if ctx.biological_sex == "male" else 12.0
        rfm = 64.0 - (20.0 * (h_m / wc_m)) + sex_offset
        if rfm < 0 or rfm > 75:
            warnings.append("Computed RFM is outside plausible physiological range; verify waist and height.")

        obs_date = max([d for d in (h_obs.observed_at, wc_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(rfm, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={
                "height_m": round(h_m, 4),
                "waist_m": round(wc_m, 4),
                "biological_sex": ctx.biological_sex,
            },
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=(
                f"Calculated ({ctx.biological_sex}): {64 + sex_offset:.0f} - 20 × ({h_m:.3f} / {wc_m:.3f}) = {rfm:.2f}%."
            ),
            explanation_fr=(
                f"Calculé ({ctx.biological_sex}) : {64 + sex_offset:.0f} - 20 × ({h_m:.3f} / {wc_m:.3f}) = {rfm:.2f}%."
            ),
            reference_id=self.metadata.reference_id,
        )
