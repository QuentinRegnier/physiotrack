"""A Body Shape Index (ABSI) calculation module — Krakauer & Krakauer (2012)."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_m, convert_mass_to_kg
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class ABSIIndicator(BaseIndicator):
    """ABSI = WC_m / (BMI^(2/3) * height_m^(1/2)) using strict SI units."""

    metadata = IndicatorMetadata(
        id="absi",
        name="A Body Shape Index (ABSI)",
        name_fr="Indice de Forme Corporelle (ABSI)",
        category="anthropometry",
        formula="ABSI = waist_m / (BMI^(2/3) * height_m^(1/2))",
        input_variables=["waist_circumference", "weight", "height"],
        required_units={"waist_circumference": "m", "weight": "kg", "height": "m"},
        output_unit="m^(11/6)·kg^(-2/3)",
        applicable_population="Adults >= 18 years; age- and sex-specific z-scores are recommended for mortality risk stratification.",
        scientific_reference="Krakauer NY, Krakauer JC. A new body shape index predicts mortality hazard independently of body mass index. PLoS ONE. 2012;7(7):e39504. DOI: 10.1371/journal.pone.0039504.",
        reference_id="krakauer_absi_2012",
        validation_status="validated",
        limitations=(
            "Raw ABSI has narrow numerical dispersion (typically ~0.065–0.095) and varies by age and sex; "
            "population z-score tables are needed for precise percentile ranking. Small tape-measure errors noticeably shift ABSI."
        ),
        limitations_fr=(
            "L'ABSI brut varie dans un intervalle étroit (~0,065–0,095) et dépend de l'âge et du sexe ; "
            "de faibles erreurs de mesure du tour de taille influencent l'indice."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires waist circumference, weight, and height.",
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
            return self._not_calculable([], warnings=["Inputs must be strictly positive."])

        bmi = w_kg / (h_m ** 2)
        absi = wc_m / ((bmi ** (2.0 / 3.0)) * (h_m ** 0.5))
        obs_date = max(
            [d for d in (wc_obs.observed_at, w_obs.observed_at, h_obs.observed_at) if d is not None],
            default=None,
        )
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(absi, 5),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={
                "waist_m": round(wc_m, 4),
                "weight_kg": round(w_kg, 2),
                "height_m": round(h_m, 4),
                "bmi_derived": round(bmi, 2),
            },
            observation_date=obs_date,
            explanation_en=(
                f"Calculated in strict SI units: {wc_m:.4f} m / (({bmi:.2f})^(2/3) × ({h_m:.3f})^(1/2)) = {absi:.5f}."
            ),
            explanation_fr=(
                f"Calculé en unités SI strictes : {wc_m:.4f} m / (({bmi:.2f})^(2/3) × ({h_m:.3f})^(1/2)) = {absi:.5f}."
            ),
            reference_id=self.metadata.reference_id,
        )
