"""European Cardiovascular Risk Models: ESC SCORE2 (40-69y) & SCORE2-OP (70-89y).

Implements the published sex-specific competing-risk equations and 4-region European
recalibration parameters from:
- SCORE2 working group and ESC Cardiovascular risk collaboration. Eur Heart J. 2021;42(25):2439-2454.
  DOI: 10.1093/eurheartj/ehab309
- SCORE2-OP working group and ESC Cardiovascular risk collaboration. Eur Heart J. 2021;42(25):2455-2467.
  DOI: 10.1093/eurheartj/ehab312

Strict clinical guardrails:
- Never computed outside validated age range (40–69 for SCORE2; 70–89 for SCORE2-OP).
- Never computed when mandatory inputs are missing.
- Never computed for users with established CVD or diabetes (distinct risk models apply).
- Explicitly separates predicted 10-year baseline risk from causal weight-change effects.
"""

from __future__ import annotations

import math

from app.core.constants import ConfidenceLevel
from app.core.units import (
    UnitConversionError,
    convert_bp_to_mmhg,
    convert_cholesterol_to_mmol_l,
)
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)

# Published SCORE2 regional recalibration scales (scale1, scale2) by sex and ESC risk region
_SCORE2_SCALES: dict[str, dict[str, tuple[float, float]]] = {
    "male": {
        "low": (-0.5699, 0.7476),
        "moderate": (-0.1565, 0.8009),
        "high": (0.3207, 0.9360),
        "very_high": (0.5836, 0.8294),
    },
    "female": {
        "low": (-0.7380, 0.7019),
        "moderate": (-0.3143, 0.7701),
        "high": (0.5710, 0.9369),
        "very_high": (0.9412, 0.8329),
    },
}

# Published SCORE2-OP regional recalibration scales (scale1, scale2) by sex and ESC risk region
_SCORE2_OP_SCALES: dict[str, dict[str, tuple[float, float]]] = {
    "male": {
        "low": (-0.34, 1.19),
        "moderate": (0.01, 1.25),
        "high": (0.08, 1.15),
        "very_high": (0.05, 0.70),
    },
    "female": {
        "low": (-0.52, 1.01),
        "moderate": (-0.10, 1.10),
        "high": (0.38, 1.09),
        "very_high": (0.38, 0.69),
    },
}


def _resolve_non_hdl_mmol(ctx: CalculationContext) -> tuple[float | None, float | None, float | None]:
    """Return (tc_mmol, hdl_mmol, non_hdl_mmol) using validated conversions."""
    tc_obs = ctx.get_obs("total_cholesterol")
    hdl_obs = ctx.get_obs("hdl_cholesterol")
    if tc_obs is not None and hdl_obs is not None:
        tc = convert_cholesterol_to_mmol_l(tc_obs.value, tc_obs.unit)
        hdl = convert_cholesterol_to_mmol_l(hdl_obs.value, hdl_obs.unit)
        return tc, hdl, max(0.0, tc - hdl)
    return None, None, None


class SCORE2Indicator(BaseIndicator):
    """ESC SCORE2 10-year risk of fatal and non-fatal cardiovascular disease (ages 40–69)."""

    metadata = IndicatorMetadata(
        id="score2",
        name="ESC SCORE2 (10-Year CVD Risk, Ages 40–69)",
        name_fr="ESC SCORE2 (Risque CV à 10 ans, 40–69 ans)",
        category="cardiovascular",
        formula="Sex-specific competing-risk Cox model recalibrated by European ESC risk region (age, smoking, SBP, TC, HDL)",
        input_variables=[
            "age (40–69)",
            "biological_sex (male/female)",
            "smoking_status",
            "systolic_bp",
            "total_cholesterol",
            "hdl_cholesterol",
            "european_risk_region",
        ],
        required_units={
            "systolic_bp": "mmHg",
            "total_cholesterol": "mmol/L",
            "hdl_cholesterol": "mmol/L",
        },
        output_unit="% (10-year risk)",
        applicable_population="Apparently healthy European adults aged 40–69 without prior atherosclerotic CVD or diabetes mellitus.",
        scientific_reference="SCORE2 working group and ESC Cardiovascular risk collaboration. SCORE2 risk prediction algorithms: new models to estimate 10-year risk of cardiovascular disease in Europe. Eur Heart J. 2021;42(25):2439-2454. DOI: 10.1093/eurheartj/ehab309.",
        reference_id="esc_score2_2021",
        validation_status="validated",
        limitations=(
            "Valid ONLY for ages 40–69 without prior CVD or diabetes in European risk regions. "
            "Estimates population-level 10-year baseline risk; it is NOT a causal model predicting individual risk reduction from weight loss."
        ),
        limitations_fr=(
            "Valide UNIQUEMENT entre 40 et 69 ans sans antécédent CV ni diabète dans les régions européennes. "
            "Estime un risque populationnel de base et NON l'effet causal d'une perte de poids."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires age (40–69), biological sex, smoking status, SBP, total cholesterol, HDL cholesterol, and European risk region.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        # Clinical exclusion checks first
        if ctx.prior_cvd_status == "yes":
            return self._not_calculable(
                [],
                warnings=["SCORE2 is not applicable to individuals with established atherosclerotic CVD."],
                explanation_en="SCORE2 applies only to primary prevention (without prior CVD).",
                explanation_fr="SCORE2 s'applique uniquement en prévention primaire (sans antécédent cardiovasculaire).",
            )
        if ctx.diabetes_status == "yes":
            return self._not_calculable(
                [],
                warnings=["SCORE2 is not applicable to individuals with diabetes (ESC recommends SCORE2-Diabetes)."],
                explanation_en="SCORE2 is not validated for individuals with diabetes mellitus; SCORE2-Diabetes applies.",
                explanation_fr="SCORE2 n'est pas validé en cas de diabète ; SCORE2-Diabetes doit être utilisé.",
            )

        missing = []
        if ctx.age_years is None:
            missing.append("date_of_birth / age")
        if ctx.biological_sex not in {"male", "female"}:
            missing.append("biological_sex (male/female)")
        if ctx.smoking_status not in {"never", "former", "current"}:
            missing.append("smoking_status")
        if ctx.european_risk_region not in {"low", "moderate", "high", "very_high"}:
            missing.append("european_risk_region")
        sbp_obs = ctx.get_obs("systolic_bp")
        if sbp_obs is None:
            missing.append("systolic_bp")
        tc_obs = ctx.get_obs("total_cholesterol")
        hdl_obs = ctx.get_obs("hdl_cholesterol")
        if tc_obs is None:
            missing.append("total_cholesterol")
        if hdl_obs is None:
            missing.append("hdl_cholesterol")

        if missing:
            return self._not_calculable(missing)

        assert ctx.age_years is not None
        if ctx.age_years < 40 or ctx.age_years >= 70:
            return self._not_calculable(
                [],
                warnings=[
                    f"Age {ctx.age_years:.1f} years is outside the validated SCORE2 age range (40–69 years)."
                ],
                explanation_en=f"SCORE2 is validated strictly for ages 40–69 (current age: {ctx.age_years:.1f}).",
                explanation_fr=f"SCORE2 est validé strictement entre 40 et 69 ans (âge actuel : {ctx.age_years:.1f}).",
            )

        try:
            sbp = convert_bp_to_mmhg(sbp_obs.value, sbp_obs.unit)
            tc, hdl, _ = _resolve_non_hdl_mmol(ctx)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        assert tc is not None and hdl is not None
        smoker = 1.0 if ctx.smoking_status == "current" else 0.0

        # Centered covariates per ESC SCORE2 supplementary methods
        cage = (ctx.age_years - 60.0) / 5.0
        csbp = (sbp - 120.0) / 20.0
        ctchol = tc - 6.0
        chdl = (hdl - 1.3) / 0.5

        if ctx.biological_sex == "male":
            lp = (
                0.3742 * cage
                + 0.6012 * smoker
                + 0.2777 * csbp
                + 0.1458 * ctchol
                - 0.2698 * chdl
                - 0.0755 * cage * smoker
                - 0.0255 * cage * csbp
                - 0.0281 * cage * ctchol
                + 0.0426 * cage * chdl
            )
            base_surv = 0.9605
        else:
            lp = (
                0.4648 * cage
                + 0.7744 * smoker
                + 0.3131 * csbp
                + 0.1002 * ctchol
                - 0.2606 * chdl
                - 0.1088 * cage * smoker
                - 0.0277 * cage * csbp
                - 0.0226 * cage * ctchol
                + 0.0613 * cage * chdl
            )
            base_surv = 0.9776

        uncalibrated_risk = 1.0 - (base_surv ** math.exp(lp))
        uncalibrated_risk = min(max(uncalibrated_risk, 1e-6), 0.999999)

        scale1, scale2 = _SCORE2_SCALES[ctx.biological_sex][ctx.european_risk_region]
        calibrated_risk = 1.0 - math.exp(-math.exp(scale1 + scale2 * math.log(-math.log(1.0 - uncalibrated_risk))))
        risk_pct = round(calibrated_risk * 100.0, 1)

        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=risk_pct,
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={
                "age_years": round(ctx.age_years, 1),
                "biological_sex": ctx.biological_sex,
                "current_smoker": bool(smoker),
                "systolic_bp_mmhg": round(sbp, 1),
                "total_cholesterol_mmol_l": round(tc, 2),
                "hdl_cholesterol_mmol_l": round(hdl, 2),
                "european_risk_region": ctx.european_risk_region,
            },
            warnings=[
                "Population-level 10-year baseline CVD event risk estimate (ESC SCORE2). "
                "Does not quantify the causal effect of changing body weight."
            ],
            observation_date=sbp_obs.observed_at,
            explanation_en=(
                f"Estimated 10-year fatal + non-fatal CVD risk = {risk_pct:.1f}% "
                f"(ESC SCORE2, {ctx.european_risk_region}-risk European region)."
            ),
            explanation_fr=(
                f"Risque estimé d'événement CV (fatal + non fatal) à 10 ans = {risk_pct:.1f}% "
                f"(ESC SCORE2, région européenne à risque {ctx.european_risk_region})."
            ),
            reference_id=self.metadata.reference_id,
        )


class SCORE2OPIndicator(BaseIndicator):
    """ESC SCORE2-OP 10-year CVD risk for older European adults (ages 70–89)."""

    metadata = IndicatorMetadata(
        id="score2_op",
        name="ESC SCORE2-OP (10-Year CVD Risk, Ages 70–89)",
        name_fr="ESC SCORE2-OP (Risque CV à 10 ans, 70–89 ans)",
        category="cardiovascular",
        formula="Competing-risk model for older European adults (ages 70–89) recalibrated by ESC risk region",
        input_variables=[
            "age (70–89)",
            "biological_sex (male/female)",
            "smoking_status",
            "systolic_bp",
            "total_cholesterol",
            "hdl_cholesterol",
            "european_risk_region",
        ],
        required_units={
            "systolic_bp": "mmHg",
            "total_cholesterol": "mmol/L",
            "hdl_cholesterol": "mmol/L",
        },
        output_unit="% (10-year risk)",
        applicable_population="Apparently healthy European older adults aged 70–89 without prior CVD or diabetes.",
        scientific_reference="SCORE2-OP working group and ESC Cardiovascular risk collaboration. SCORE2-OP risk prediction algorithms: estimating incident cardiovascular event risk in older persons in four geographical risk regions. Eur Heart J. 2021;42(25):2455-2467. DOI: 10.1093/eurheartj/ehab312.",
        reference_id="esc_score2_op_2021",
        validation_status="validated",
        limitations=(
            "Valid ONLY for ages 70–89 without prior CVD or diabetes in European risk regions. "
            "Treatment decisions in older adults require individualized clinical assessment."
        ),
        limitations_fr=(
            "Valide UNIQUEMENT entre 70 et 89 ans sans antécédent CV ni diabète. "
            "L'interprétation nécessite une évaluation médicale individualisée."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires age (70–89), biological sex, smoking status, SBP, total cholesterol, HDL cholesterol, and European risk region.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        if ctx.prior_cvd_status == "yes" or ctx.diabetes_status == "yes":
            return self._not_calculable(
                [],
                warnings=["SCORE2-OP is validated only for primary prevention without diabetes or prior CVD."],
            )
        missing = []
        if ctx.age_years is None:
            missing.append("date_of_birth / age")
        if ctx.biological_sex not in {"male", "female"}:
            missing.append("biological_sex (male/female)")
        if ctx.smoking_status not in {"never", "former", "current"}:
            missing.append("smoking_status")
        if ctx.european_risk_region not in {"low", "moderate", "high", "very_high"}:
            missing.append("european_risk_region")
        sbp_obs = ctx.get_obs("systolic_bp")
        tc_obs = ctx.get_obs("total_cholesterol")
        hdl_obs = ctx.get_obs("hdl_cholesterol")
        if sbp_obs is None:
            missing.append("systolic_bp")
        if tc_obs is None:
            missing.append("total_cholesterol")
        if hdl_obs is None:
            missing.append("hdl_cholesterol")
        if missing:
            return self._not_calculable(missing)

        assert ctx.age_years is not None
        if ctx.age_years < 70 or ctx.age_years > 89:
            return self._not_calculable(
                [],
                warnings=[f"Age {ctx.age_years:.1f} years is outside validated SCORE2-OP age range (70–89 years)."],
            )

        try:
            sbp = convert_bp_to_mmhg(sbp_obs.value, sbp_obs.unit)
            tc, hdl, _ = _resolve_non_hdl_mmol(ctx)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        assert tc is not None and hdl is not None
        smoker = 1.0 if ctx.smoking_status == "current" else 0.0
        cage = ctx.age_years - 73.0
        csbp = sbp - 150.0
        ctchol = tc - 6.0
        chdl = hdl - 1.4

        if ctx.biological_sex == "male":
            lp = (
                0.0634 * cage
                + 0.3595 * smoker
                + 0.0092 * csbp
                + 0.0850 * ctchol
                - 0.3564 * chdl
                - 0.0174 * cage * smoker
                - 0.0007 * cage * csbp
                - 0.0052 * cage * ctchol
                + 0.0156 * cage * chdl
            )
            base_surv = 0.7576
            mean_lp = 0.0929
        else:
            lp = (
                0.0789 * cage
                + 0.4933 * smoker
                + 0.0102 * csbp
                + 0.0605 * ctchol
                - 0.3040 * chdl
                - 0.0255 * cage * smoker
                - 0.0005 * cage * csbp
                - 0.0026 * cage * ctchol
                + 0.0091 * cage * chdl
            )
            base_surv = 0.8082
            mean_lp = 0.229

        uncalibrated_risk = 1.0 - (base_surv ** math.exp(lp - mean_lp))
        uncalibrated_risk = min(max(uncalibrated_risk, 1e-6), 0.999999)
        scale1, scale2 = _SCORE2_OP_SCALES[ctx.biological_sex][ctx.european_risk_region]
        calibrated_risk = 1.0 - math.exp(-math.exp(scale1 + scale2 * math.log(-math.log(1.0 - uncalibrated_risk))))
        risk_pct = round(calibrated_risk * 100.0, 1)

        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=risk_pct,
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=ConfidenceLevel.MODERATE_CONFIDENCE.value,
            inputs_used={
                "age_years": round(ctx.age_years, 1),
                "biological_sex": ctx.biological_sex,
                "current_smoker": bool(smoker),
                "systolic_bp_mmhg": round(sbp, 1),
                "total_cholesterol_mmol_l": round(tc, 2),
                "hdl_cholesterol_mmol_l": round(hdl, 2),
                "european_risk_region": ctx.european_risk_region,
            },
            warnings=[
                "Population-level 10-year CVD risk estimate for older European adults (ESC SCORE2-OP)."
            ],
            observation_date=sbp_obs.observed_at,
            explanation_en=f"Estimated 10-year CVD risk = {risk_pct:.1f}% (ESC SCORE2-OP, {ctx.european_risk_region} region).",
            explanation_fr=f"Risque CV estimé à 10 ans = {risk_pct:.1f}% (ESC SCORE2-OP, région {ctx.european_risk_region}).",
            reference_id=self.metadata.reference_id,
        )
