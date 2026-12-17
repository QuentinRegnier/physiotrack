"""Weight-Adjusted Waist Index (WWI) calculation module — Park et al. (2018)."""

from __future__ import annotations

import math

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_cm, convert_mass_to_kg
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class WWIIndicator(BaseIndicator):
    """WWI = waist_cm / sqrt(weight_kg) (Park et al. 2018)."""

    metadata = IndicatorMetadata(
        id="wwi",
        name="Weight-Adjusted Waist Index (WWI)",
        name_fr="Indice de Tour de Taille Ajusté au Poids (WWI)",
        category="anthropometry",
        formula="WWI = waist_cm / sqrt(weight_kg)",
        input_variables=["waist_circumference", "weight"],
        required_units={"waist_circumference": "cm", "weight": "kg"},
        output_unit="cm/√kg",
        applicable_population="Adults; inversely associated with muscle mass and positively associated with central adiposity.",
        scientific_reference="Park Y, Kim NH, Kwon TY, Kim SG. A novel adiposity index as an integrated predictor of cardiometabolic disease morbidity and mortality. Sci Rep. 2018;8:16753. DOI: 10.1038/s41598-018-35073-4.",
        reference_id="park_wwi_2018",
        validation_status="surrogate_validated",
        limitations=(
            "Emerging anthropometric index without globally standardized clinical diagnostic thresholds; "
            "useful primarily as a complementary longitudinal research metric alongside direct muscle and waist measures."
        ),
        limitations_fr=(
            "Indice anthropométrique récent sans seuils diagnostiques cliniques universels ; "
            "utile en suivi longitudinal complémentaire."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires waist circumference and body weight.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        wc_obs = ctx.get_obs("waist_circumference")
        w_obs = ctx.get_obs("weight")
        missing = []
        if wc_obs is None:
            missing.append("waist_circumference")
        if w_obs is None:
            missing.append("weight")
        if missing:
            return self._not_calculable(missing)

        try:
            wc_cm = convert_length_to_cm(wc_obs.value, wc_obs.unit)
            w_kg = convert_mass_to_kg(w_obs.value, w_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if wc_cm <= 0 or w_kg <= 0:
            return self._not_calculable([], warnings=["Waist circumference and weight must be positive."])

        wwi = wc_cm / math.sqrt(w_kg)
        obs_date = max([d for d in (wc_obs.observed_at, w_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(wwi, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={"waist_cm": round(wc_cm, 2), "weight_kg": round(w_kg, 2)},
            observation_date=obs_date,
            explanation_en=f"WWI = {wc_cm:.1f} cm / sqrt({w_kg:.2f} kg) = {wwi:.2f} cm/√kg.",
            explanation_fr=f"WWI = {wc_cm:.1f} cm / sqrt({w_kg:.2f} kg) = {wwi:.2f} cm/√kg.",
            reference_id=self.metadata.reference_id,
        )
