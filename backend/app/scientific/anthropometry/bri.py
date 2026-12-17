"""Body Roundness Index (BRI) calculation module — Thomas et al. (2013)."""

from __future__ import annotations

import math

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_m
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class BRIIndicator(BaseIndicator):
    """Exact Body Roundness Index (Thomas et al. 2013):
    BRI = 364.2 - 365.5 * sqrt(1 - (WC_m / (pi * height_m))^2)
    (Equivalently with semi-minor axis WC/(2*pi) and semi-major axis 0.5*height.)
    """

    metadata = IndicatorMetadata(
        id="bri",
        name="Body Roundness Index (BRI)",
        name_fr="Indice de Rondeur Corporelle (BRI)",
        category="anthropometry",
        formula="BRI = 364.2 - 365.5 * sqrt(1 - (waist_m / (pi * height_m))^2)",
        input_variables=["waist_circumference", "height"],
        required_units={"waist_circumference": "m", "height": "m"},
        output_unit="index",
        applicable_population="Adults >= 18 years; models body geometry as an ellipse to quantify central adiposity.",
        scientific_reference="Thomas DM, Bredlau C, Bosy-Westphal A, et al. Relationships between body roundness with body fat and visceral adipose tissue emerging from a new geometrical model. Obesity. 2013;21(11):2264-2271. DOI: 10.1002/oby.20408.",
        reference_id="thomas_bri_2013",
        validation_status="validated",
        limitations=(
            "Mathematical domain requires waist_m < pi * height_m. Optimal clinical cut-offs vary across cohorts "
            "(e.g., Zhang et al. JAMA Netw Open 2024 observed a U-shaped mortality association); BRI is an anthropometric surrogate."
        ),
        limitations_fr=(
            "Domaine mathématique : tour de taille < pi × taille. Les seuils cliniques optimaux varient selon les cohortes ; "
            "le BRI demeure un estimateur géométrique indirect."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires waist circumference and standing height in compatible length units.",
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
            wc_m = convert_length_to_m(wc_obs.value, wc_obs.unit)
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if wc_m <= 0 or h_m <= 0:
            return self._not_calculable([], warnings=["Waist circumference and height must be positive."])

        ratio = wc_m / (math.pi * h_m)
        if ratio >= 1.0:
            return self._not_calculable(
                [],
                warnings=[
                    "Out of mathematical domain: waist / (pi * height) >= 1.0; check measurement units."
                ],
            )

        eccentricity = math.sqrt(1.0 - (ratio ** 2))
        bri = 364.2 - 365.5 * eccentricity
        obs_date = max([d for d in (wc_obs.observed_at, h_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(bri, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={
                "waist_m": round(wc_m, 4),
                "height_m": round(h_m, 4),
                "eccentricity": round(eccentricity, 5),
            },
            observation_date=obs_date,
            explanation_en=f"Eccentricity = {eccentricity:.4f}; BRI = 364.2 - 365.5 × {eccentricity:.4f} = {bri:.2f}.",
            explanation_fr=f"Excentricité = {eccentricity:.4f} ; BRI = 364.2 - 365.5 × {eccentricity:.4f} = {bri:.2f}.",
            reference_id=self.metadata.reference_id,
        )
