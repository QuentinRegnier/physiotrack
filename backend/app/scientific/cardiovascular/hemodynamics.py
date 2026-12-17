"""Cardiovascular hemodynamic indicators: Pulse Pressure and Approximate Mean Arterial Pressure (MAP)."""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_bp_to_mmhg
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class PulsePressureIndicator(BaseIndicator):
    """Pulse Pressure = Systolic BP - Diastolic BP (mmHg)."""

    metadata = IndicatorMetadata(
        id="pulse_pressure",
        name="Pulse Pressure (PP)",
        name_fr="Pression Pulsée (PP)",
        category="cardiovascular",
        formula="PP = systolic_bp_mmHg - diastolic_bp_mmHg",
        input_variables=["systolic_bp", "diastolic_bp"],
        required_units={"systolic_bp": "mmHg", "diastolic_bp": "mmHg"},
        output_unit="mmHg",
        applicable_population="Adults; elevated pulse pressure (>= 60 mmHg, especially in older adults) reflects increased arterial stiffness.",
        scientific_reference="McEvoy JW et al. 2024 ESC Guidelines for the management of elevated blood pressure and hypertension. Eur Heart J. 2024;45(38):3912-4018. DOI: 10.1093/eurheartj/ehae178.",
        reference_id="esc_bp_2024",
        validation_status="validated",
        limitations="Single resting cuff reading may not reflect ambulatory pulse pressure; interpret with resting average.",
        limitations_fr="Une mesure isolée au brassard peut différer de la pression pulsée ambulatoire moyenne.",
        calculation_version="1.0.0",
        missing_data_requirements="Requires systolic and diastolic blood pressure from the same measurement session.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        sbp_obs = ctx.get_obs("systolic_bp")
        dbp_obs = ctx.get_obs("diastolic_bp")
        missing = [k for k, o in [("systolic_bp", sbp_obs), ("diastolic_bp", dbp_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        try:
            sbp = convert_bp_to_mmhg(sbp_obs.value, sbp_obs.unit)
            dbp = convert_bp_to_mmhg(dbp_obs.value, dbp_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if sbp <= dbp or dbp <= 0:
            return self._not_calculable([], warnings=["Systolic BP must exceed diastolic BP and both must be positive."])

        pp = sbp - dbp
        obs_date = max([d for d in (sbp_obs.observed_at, dbp_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(pp, 1),
            unit="mmHg",
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={"systolic_bp_mmhg": round(sbp, 1), "diastolic_bp_mmhg": round(dbp, 1)},
            observation_date=obs_date,
            explanation_en=f"Pulse Pressure = {sbp:.0f} - {dbp:.0f} = {pp:.0f} mmHg.",
            explanation_fr=f"Pression Pulsée = {sbp:.0f} - {dbp:.0f} = {pp:.0f} mmHg.",
            reference_id=self.metadata.reference_id,
        )


class ApproximateMAPIndicator(BaseIndicator):
    """Approximate Mean Arterial Pressure: MAP ≈ DBP + (SBP - DBP) / 3 (mmHg).

    Explicitly labeled as a standard brachial cuff approximation.
    """

    metadata = IndicatorMetadata(
        id="map_estimate",
        name="Mean Arterial Pressure — Estimate (MAP)",
        name_fr="Pression Artérielle Moyenne — Estimation (PAM)",
        category="cardiovascular",
        formula="MAP (estimate) = diastolic_bp + (systolic_bp - diastolic_bp) / 3",
        input_variables=["systolic_bp", "diastolic_bp"],
        required_units={"systolic_bp": "mmHg", "diastolic_bp": "mmHg"},
        output_unit="mmHg",
        applicable_population="Adults at resting heart rates; standard clinical approximation from brachial cuff BP.",
        scientific_reference="Meaney E, Alva F, Moguel R, Meaney A, Alva J, Webel R. Formula and nomogram for the sphygmomanometric calculation of the mean arterial pressure. Heart. 2000;84(1):64. DOI: 10.1136/heart.84.1.64.",
        reference_id="meaney_map_2000",
        validation_status="surrogate_validated",
        limitations=(
            "Approximation assuming diastole occupies ~2/3 of the cardiac cycle; becomes less accurate during tachycardia "
            "or altered arterial compliance. Always labeled as an estimate rather than direct intra-arterial MAP."
        ),
        limitations_fr=(
            "Approximation supposant que la diastole représente 2/3 du cycle cardiaque ; "
            "estimation non équivalente à une mesure intra-artérielle directe."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires systolic and diastolic blood pressure.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        sbp_obs = ctx.get_obs("systolic_bp")
        dbp_obs = ctx.get_obs("diastolic_bp")
        missing = [k for k, o in [("systolic_bp", sbp_obs), ("diastolic_bp", dbp_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        try:
            sbp = convert_bp_to_mmhg(sbp_obs.value, sbp_obs.unit)
            dbp = convert_bp_to_mmhg(dbp_obs.value, dbp_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if sbp <= dbp or dbp <= 0:
            return self._not_calculable([], warnings=["Systolic BP must exceed diastolic BP."])

        map_est = dbp + (sbp - dbp) / 3.0
        obs_date = max([d for d in (sbp_obs.observed_at, dbp_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(map_est, 1),
            unit="mmHg",
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={"systolic_bp_mmhg": round(sbp, 1), "diastolic_bp_mmhg": round(dbp, 1)},
            warnings=["Approximate estimate derived from brachial cuff SBP/DBP (DBP + PP/3)."],
            observation_date=obs_date,
            explanation_en=f"MAP (estimate) = {dbp:.0f} + ({sbp:.0f} - {dbp:.0f}) / 3 = {map_est:.1f} mmHg.",
            explanation_fr=f"PAM (estimation) = {dbp:.0f} + ({sbp:.0f} - {dbp:.0f}) / 3 = {map_est:.1f} mmHg.",
            reference_id=self.metadata.reference_id,
        )
