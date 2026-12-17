"""Body Adiposity Index (BAI) calculation module — Bergman et al. (2011)."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_cm, convert_length_to_m
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class BAIIndicator(BaseIndicator):
    """BAI = (hip_cm / height_m^1.5) - 18."""

    metadata = IndicatorMetadata(
        id="bai",
        name="Body Adiposity Index (BAI)",
        name_fr="Indice d'Adiposité Corporelle (BAI)",
        category="anthropometry",
        formula="BAI = (hip_cm / (height_m ^ 1.5)) - 18",
        input_variables=["hip_circumference", "height"],
        required_units={"hip_circumference": "cm", "height": "m"},
        output_unit="%",
        applicable_population="Adults; originally derived in Mexican-American and African-American cohorts.",
        scientific_reference="Bergman RN, Stefanovski D, Buchanan TA, et al. A better index of body adiposity. Obesity. 2011;19(5):1083-1089. DOI: 10.1038/oby.2011.38.",
        reference_id="bergman_bai_2011",
        validation_status="surrogate_validated",
        limitations=(
            "Substantial systematic bias compared with DXA at low and high adiposity levels; "
            "generally less accurate than RFM or direct body-composition imaging and does not incorporate waist circumference."
        ),
        limitations_fr=(
            "Biais systématique notable par rapport à la DXA aux niveaux faibles et élevés d'adiposité ; "
            "ne tient pas compte du tour de taille."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires hip circumference and standing height.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        hip_obs = ctx.get_obs("hip_circumference")
        h_obs = ctx.get_obs("height")
        missing = []
        if hip_obs is None:
            missing.append("hip_circumference")
        if h_obs is None:
            missing.append("height")
        if missing:
            return self._not_calculable(missing)

        try:
            hip_cm = convert_length_to_cm(hip_obs.value, hip_obs.unit)
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if hip_cm <= 0 or h_m <= 0:
            return self._not_calculable([], warnings=["Hip circumference and height must be positive."])

        bai = (hip_cm / (h_m ** 1.5)) - 18.0
        obs_date = max([d for d in (hip_obs.observed_at, h_obs.observed_at) if d is not None], default=None)
        warnings = []
        if bai < 0:
            warnings.append("Computed BAI is negative; verify hip and height measurements.")

        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(bai, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.LOW_CONFIDENCE.value,
            inputs_used={"hip_cm": round(hip_cm, 2), "height_m": round(h_m, 4)},
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=f"Calculated as ({hip_cm:.1f} / {h_m:.3f}^1.5) - 18 = {bai:.2f}% (anthropometric estimate).",
            explanation_fr=f"Calculé comme ({hip_cm:.1f} / {h_m:.3f}^1.5) - 18 = {bai:.2f}% (estimation anthropométrique).",
            reference_id=self.metadata.reference_id,
        )
