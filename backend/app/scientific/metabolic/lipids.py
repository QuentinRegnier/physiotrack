"""Lipid indicators: Non-HDL-C, TG/HDL (molar & mass), LDL/HDL, TC/HDL.

Note: ApoB and Lipoprotein(a) remain strictly independent laboratory inputs and are NEVER inferred.
"""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import (
    UnitConversionError,
    convert_cholesterol_to_mmol_l,
    convert_triglycerides_to_mmol_l,
)
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class NonHDLIndicator(BaseIndicator):
    """Non-HDL Cholesterol = Total Cholesterol - HDL Cholesterol (in mmol/L)."""

    metadata = IndicatorMetadata(
        id="non_hdl_cholesterol",
        name="Non-HDL Cholesterol",
        name_fr="Cholestérol Non-HDL",
        category="metabolic",
        formula="Non-HDL-C = total_cholesterol - hdl_cholesterol",
        input_variables=["total_cholesterol", "hdl_cholesterol"],
        required_units={"total_cholesterol": "mmol/L (or mg/dL)", "hdl_cholesterol": "mmol/L (or mg/dL)"},
        output_unit="mmol/L",
        applicable_population="Adults; used directly in ESC SCORE2 and dyslipidemia guidelines (ESC/EAS 2019).",
        scientific_reference="Mach F, Baigent C, Catapano AL, et al. 2019 ESC/EAS Guidelines for the management of dyslipidaemias. Eur Heart J. 2020;41(1):111-188. DOI: 10.1093/eurheartj/ehz455.",
        reference_id="esc_eas_lipids_2019",
        validation_status="validated",
        limitations=(
            "Captures all atherogenic apoB-containing lipoproteins, but does not replace direct ApoB or Lp(a) measurement "
            "when discordant particle counts or elevated Lp(a) are suspected."
        ),
        limitations_fr=(
            "Inclut les lipoprotéines athérogènes mais ne remplace pas un dosage direct d'ApoB ou de Lp(a)."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires total cholesterol and HDL cholesterol.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        direct_obs = ctx.get_obs("non_hdl_cholesterol")
        if direct_obs is not None:
            try:
                val = convert_cholesterol_to_mmol_l(direct_obs.value, direct_obs.unit)
            except UnitConversionError as exc:
                return self._not_calculable([], warnings=[str(exc)])
            return IndicatorCalculationOutput(
                indicator_id=self.metadata.id,
                metadata=self.metadata,
                value=round(val, 2),
                unit="mmol/L",
                calculable=True,
                confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
                inputs_used={"non_hdl_reported_mmol_l": round(val, 2)},
                observation_date=direct_obs.observed_at,
                explanation_en=f"Directly reported laboratory Non-HDL-C = {val:.2f} mmol/L.",
                explanation_fr=f"Cholestérol Non-HDL directement reporté = {val:.2f} mmol/L.",
                reference_id=self.metadata.reference_id,
            )

        tc_obs = ctx.get_obs("total_cholesterol")
        hdl_obs = ctx.get_obs("hdl_cholesterol")
        missing = [k for k, o in [("total_cholesterol", tc_obs), ("hdl_cholesterol", hdl_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        try:
            tc_mmol = convert_cholesterol_to_mmol_l(tc_obs.value, tc_obs.unit)
            hdl_mmol = convert_cholesterol_to_mmol_l(hdl_obs.value, hdl_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        non_hdl = tc_mmol - hdl_mmol
        if non_hdl < 0:
            return self._not_calculable([], warnings=["HDL cholesterol exceeds total cholesterol; verify inputs."])

        obs_date = max([d for d in (tc_obs.observed_at, hdl_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(non_hdl, 2),
            unit="mmol/L",
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={
                "total_cholesterol_mmol_l": round(tc_mmol, 2),
                "hdl_cholesterol_mmol_l": round(hdl_mmol, 2),
            },
            observation_date=obs_date,
            explanation_en=f"Non-HDL-C = {tc_mmol:.2f} - {hdl_mmol:.2f} = {non_hdl:.2f} mmol/L ({non_hdl * 38.67:.0f} mg/dL).",
            explanation_fr=f"Non-HDL-C = {tc_mmol:.2f} - {hdl_mmol:.2f} = {non_hdl:.2f} mmol/L ({non_hdl * 38.67:.0f} mg/dL).",
            reference_id=self.metadata.reference_id,
        )


class TGHDLRatioIndicator(BaseIndicator):
    """Molar TG / HDL-C ratio in mmol/L (note: mass ratio in mg/dL equals molar ratio × 2.29)."""

    metadata = IndicatorMetadata(
        id="tg_hdl_ratio",
        name="TG / HDL-C Molar Ratio (mmol/L)",
        name_fr="Rapport TG / HDL-C Molaire (mmol/L)",
        category="metabolic",
        formula="TG/HDL (molar) = triglycerides_mmol_L / hdl_cholesterol_mmol_L",
        input_variables=["triglycerides", "hdl_cholesterol"],
        required_units={"triglycerides": "mmol/L", "hdl_cholesterol": "mmol/L"},
        output_unit="molar ratio",
        applicable_population="Fasting adults; atherogenic dyslipidemia surrogate.",
        scientific_reference="McLaughlin T et al. Ann Intern Med. 2003;139(10):802-809; Gaziano JM et al. Circulation. 1997;96(8):2520-2525.",
        reference_id="mclaughlin_tghdl_2003",
        validation_status="surrogate_validated",
        limitations=(
            "Reported in SI molar units (mmol/L ÷ mmol/L). Multiply by 2.29 for mg/dL mass ratio. "
            "Thresholds vary by ethnicity and fasting status."
        ),
        limitations_fr=(
            "Exprimé en rapport molaire SI (mmol/L ÷ mmol/L ; multiplier par 2,29 pour mg/dL). "
            "Sensible au jeûne et variable selon l'origine ethnique."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires triglycerides and HDL cholesterol.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        tg_obs = ctx.get_obs("triglycerides")
        hdl_obs = ctx.get_obs("hdl_cholesterol")
        missing = [k for k, o in [("triglycerides", tg_obs), ("hdl_cholesterol", hdl_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        try:
            tg_mmol = convert_triglycerides_to_mmol_l(tg_obs.value, tg_obs.unit)
            hdl_mmol = convert_cholesterol_to_mmol_l(hdl_obs.value, hdl_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if tg_mmol <= 0 or hdl_mmol <= 0:
            return self._not_calculable([], warnings=["Triglycerides and HDL must be positive."])

        ratio = tg_mmol / hdl_mmol
        warnings = []
        conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
        if tg_obs.fasting_status == "no":
            warnings.append("Non-fasting triglycerides elevate TG/HDL ratio transiently.")
            conf = ConfidenceLevel.LOW_CONFIDENCE.value

        obs_date = max([d for d in (tg_obs.observed_at, hdl_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(ratio, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={
                "triglycerides_mmol_l": round(tg_mmol, 3),
                "hdl_mmol_l": round(hdl_mmol, 3),
                "mass_ratio_mg_dl_equivalent": round(ratio * 2.29, 2),
            },
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=f"TG/HDL (molar) = {tg_mmol:.2f} / {hdl_mmol:.2f} = {ratio:.2f} (mg/dL ratio ≈ {ratio * 2.29:.2f}).",
            explanation_fr=f"TG/HDL (molaire) = {tg_mmol:.2f} / {hdl_mmol:.2f} = {ratio:.2f} (rapport mg/dL ≈ {ratio * 2.29:.2f}).",
            reference_id=self.metadata.reference_id,
        )


class TCHDLRatioIndicator(BaseIndicator):
    """Total Cholesterol / HDL-C ratio."""

    metadata = IndicatorMetadata(
        id="tc_hdl_ratio",
        name="Total Cholesterol / HDL-C Ratio",
        name_fr="Rapport Cholestérol Total / HDL-C",
        category="metabolic",
        formula="TC/HDL = total_cholesterol / hdl_cholesterol",
        input_variables=["total_cholesterol", "hdl_cholesterol"],
        required_units={"total_cholesterol": "mmol/L", "hdl_cholesterol": "mmol/L"},
        output_unit="ratio",
        applicable_population="Adults; unit-invariant ratio (same in mmol/L and mg/dL).",
        scientific_reference="Lewington S et al. Prospective Studies Collaboration. Lancet. 2007;370(9602):1829-1839. DOI: 10.1016/S0140-6736(07)61778-4.",
        reference_id="psc_lipids_2007",
        validation_status="validated",
        limitations="Ratios can mask absolute elevations in LDL-C or ApoB when HDL-C is very high.",
        limitations_fr="Un ratio favorable peut masquer une élévation absolue du LDL-C ou de l'ApoB si le HDL-C est très élevé.",
        calculation_version="1.0.0",
        missing_data_requirements="Requires total cholesterol and HDL cholesterol.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        tc_obs = ctx.get_obs("total_cholesterol")
        hdl_obs = ctx.get_obs("hdl_cholesterol")
        missing = [k for k, o in [("total_cholesterol", tc_obs), ("hdl_cholesterol", hdl_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)
        try:
            tc_mmol = convert_cholesterol_to_mmol_l(tc_obs.value, tc_obs.unit)
            hdl_mmol = convert_cholesterol_to_mmol_l(hdl_obs.value, hdl_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])
        if tc_mmol <= 0 or hdl_mmol <= 0:
            return self._not_calculable([], warnings=["Total cholesterol and HDL must be positive."])
        ratio = tc_mmol / hdl_mmol
        obs_date = max([d for d in (tc_obs.observed_at, hdl_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(ratio, 2),
            unit="ratio",
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={"total_cholesterol_mmol_l": round(tc_mmol, 2), "hdl_mmol_l": round(hdl_mmol, 2)},
            observation_date=obs_date,
            explanation_en=f"TC/HDL = {tc_mmol:.2f} / {hdl_mmol:.2f} = {ratio:.2f}.",
            explanation_fr=f"CT/HDL = {tc_mmol:.2f} / {hdl_mmol:.2f} = {ratio:.2f}.",
            reference_id=self.metadata.reference_id,
        )


class LDLHDLRatioIndicator(BaseIndicator):
    """LDL-C / HDL-C ratio."""

    metadata = IndicatorMetadata(
        id="ldl_hdl_ratio",
        name="LDL-C / HDL-C Ratio",
        name_fr="Rapport LDL-C / HDL-C",
        category="metabolic",
        formula="LDL/HDL = ldl_cholesterol / hdl_cholesterol",
        input_variables=["ldl_cholesterol", "hdl_cholesterol"],
        required_units={"ldl_cholesterol": "mmol/L", "hdl_cholesterol": "mmol/L"},
        output_unit="ratio",
        applicable_population="Adults; unit-invariant ratio.",
        scientific_reference="Mach F, Baigent C, Catapano AL, et al. 2019 ESC/EAS Guidelines. Eur Heart J. 2020;41(1):111-188. DOI: 10.1093/eurheartj/ehz455.",
        reference_id="esc_eas_lipids_2019",
        validation_status="validated",
        limitations="Modern ESC/EAS guidelines prioritize absolute LDL-C, Non-HDL-C, and ApoB over lipid ratios.",
        limitations_fr="Les recommandations ESC/EAS privilégient les valeurs absolues de LDL-C, Non-HDL-C et ApoB.",
        calculation_version="1.0.0",
        missing_data_requirements="Requires LDL cholesterol and HDL cholesterol.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        ldl_obs = ctx.get_obs("ldl_cholesterol")
        hdl_obs = ctx.get_obs("hdl_cholesterol")
        missing = [k for k, o in [("ldl_cholesterol", ldl_obs), ("hdl_cholesterol", hdl_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)
        try:
            ldl_mmol = convert_cholesterol_to_mmol_l(ldl_obs.value, ldl_obs.unit)
            hdl_mmol = convert_cholesterol_to_mmol_l(hdl_obs.value, hdl_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])
        if ldl_mmol <= 0 or hdl_mmol <= 0:
            return self._not_calculable([], warnings=["LDL and HDL must be positive."])
        ratio = ldl_mmol / hdl_mmol
        obs_date = max([d for d in (ldl_obs.observed_at, hdl_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(ratio, 2),
            unit="ratio",
            calculable=True,
            confidence=ConfidenceLevel.HIGH_CONFIDENCE.value,
            inputs_used={"ldl_cholesterol_mmol_l": round(ldl_mmol, 2), "hdl_mmol_l": round(hdl_mmol, 2)},
            observation_date=obs_date,
            explanation_en=f"LDL/HDL = {ldl_mmol:.2f} / {hdl_mmol:.2f} = {ratio:.2f}.",
            explanation_fr=f"LDL/HDL = {ldl_mmol:.2f} / {hdl_mmol:.2f} = {ratio:.2f}.",
            reference_id=self.metadata.reference_id,
        )
