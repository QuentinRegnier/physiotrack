"""Glycemic and insulin-resistance surrogate indicators: HOMA-IR, QUICKI, TyG."""

from __future__ import annotations

import math

from app.core.constants import ConfidenceLevel
from app.core.units import (
    UnitConversionError,
    convert_glucose_to_mg_dl,
    convert_glucose_to_mmol_l,
    convert_insulin_to_uu_ml,
    convert_triglycerides_to_mg_dl,
)
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class HOMAIRIndicator(BaseIndicator):
    """HOMA-IR = (fasting_glucose_mmol_L * fasting_insulin_uU_mL) / 22.5
    Equivalently (fasting_glucose_mg_dL * fasting_insulin_uU_mL) / 405.
    """

    metadata = IndicatorMetadata(
        id="homa_ir",
        name="HOMA-IR (Homeostatic Model Assessment of Insulin Resistance)",
        name_fr="HOMA-IR (Modèle Homéostatique d'Insulinorésistance)",
        category="metabolic",
        formula="HOMA-IR = (fasting_glucose_mmol_L × fasting_insulin_µU_mL) / 22.5",
        input_variables=["fasting_glucose", "fasting_insulin"],
        required_units={"fasting_glucose": "mmol/L (or mg/dL)", "fasting_insulin": "µU/mL (or pmol/L)"},
        output_unit="index",
        applicable_population="Fasting adults not on exogenous insulin therapy.",
        scientific_reference="Matthews DR, Hosker JP, Rudenski AS, Naylor BA, Treacher DF, Turner RC. Diabetologia. 1985;28(7):412-419. DOI: 10.1007/BF00280883.",
        reference_id="matthews_homair_1985",
        validation_status="surrogate_validated",
        limitations=(
            "Surrogate index reflecting mainly hepatic insulin resistance; requires strictly fasting samples. "
            "Insulin assay standardization varies across laboratories, and population cut-offs vary (commonly 2.0–2.5). "
            "Not valid in individuals receiving exogenous insulin."
        ),
        limitations_fr=(
            "Indice indirect reflétant surtout l'insulinorésistance hépatique ; exige un prélèvement strictement à jeun. "
            "Les seuils varient selon les laboratoires et populations."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires fasting glucose and fasting insulin from compatible fasting blood draw.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        g_obs = ctx.get_obs("fasting_glucose")
        ins_obs = ctx.get_obs("fasting_insulin")
        missing = [k for k, o in [("fasting_glucose", g_obs), ("fasting_insulin", ins_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        if g_obs.fasting_status == "no" or ins_obs.fasting_status == "no":
            return self._not_calculable(
                [],
                warnings=["Non-fasting glucose or insulin cannot be used in HOMA-IR."],
            )

        try:
            g_mmol = convert_glucose_to_mmol_l(g_obs.value, g_obs.unit)
            ins_uu = convert_insulin_to_uu_ml(ins_obs.value, ins_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if g_mmol <= 0 or ins_uu <= 0:
            return self._not_calculable([], warnings=["Glucose and insulin must be strictly positive."])

        warnings = ["Surrogate index of insulin resistance; not equivalent to hyperinsulinemic-euglycemic clamp."]
        conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
        if g_obs.fasting_status != "yes" or ins_obs.fasting_status != "yes":
            warnings.append("Fasting status was not explicitly confirmed as 'yes' for both glucose and insulin.")
            conf = ConfidenceLevel.LOW_CONFIDENCE.value

        homa = (g_mmol * ins_uu) / 22.5
        obs_date = max([d for d in (g_obs.observed_at, ins_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(homa, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={
                "fasting_glucose_mmol_l": round(g_mmol, 3),
                "fasting_insulin_uu_ml": round(ins_uu, 2),
            },
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=f"HOMA-IR = ({g_mmol:.2f} mmol/L × {ins_uu:.2f} µU/mL) / 22.5 = {homa:.2f}.",
            explanation_fr=f"HOMA-IR = ({g_mmol:.2f} mmol/L × {ins_uu:.2f} µU/mL) / 22,5 = {homa:.2f}.",
            reference_id=self.metadata.reference_id,
        )


class QUICKIIndicator(BaseIndicator):
    """QUICKI = 1 / [log10(fasting_insulin_uU_mL) + log10(fasting_glucose_mg_dL)]."""

    metadata = IndicatorMetadata(
        id="quicki",
        name="QUICKI (Quantitative Insulin Sensitivity Check Index)",
        name_fr="QUICKI (Indice Quantitatif de Sensibilité à l'Insuline)",
        category="metabolic",
        formula="QUICKI = 1 / [log10(fasting_insulin_µU_mL) + log10(fasting_glucose_mg_dL)]",
        input_variables=["fasting_glucose", "fasting_insulin"],
        required_units={"fasting_glucose": "mg/dL (converted from mmol/L)", "fasting_insulin": "µU/mL"},
        output_unit="index",
        applicable_population="Fasting adults not on exogenous insulin; higher values indicate greater insulin sensitivity.",
        scientific_reference="Katz A, Nambi SS, Mather K, et al. Quantitative insulin sensitivity check index: a simple, accurate method for assessing insulin sensitivity in humans. J Clin Endocrinol Metab. 2000;85(7):2402-2410. DOI: 10.1210/jcem.85.7.6661.",
        reference_id="katz_quicki_2000",
        validation_status="surrogate_validated",
        limitations=(
            "Surrogate index derived from the same fasting inputs as HOMA-IR (inverse logarithmic transform); "
            "do not double-count HOMA-IR and QUICKI as independent risk factors."
        ),
        limitations_fr=(
            "Indice indirect basé sur les mêmes entrées que le HOMA-IR ; ne pas les compter comme deux facteurs indépendants."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires fasting glucose and fasting insulin.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        g_obs = ctx.get_obs("fasting_glucose")
        ins_obs = ctx.get_obs("fasting_insulin")
        missing = [k for k, o in [("fasting_glucose", g_obs), ("fasting_insulin", ins_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        if g_obs.fasting_status == "no" or ins_obs.fasting_status == "no":
            return self._not_calculable(
                [],
                warnings=["Non-fasting glucose or insulin cannot be used in QUICKI."],
            )

        try:
            g_mgdl = convert_glucose_to_mg_dl(g_obs.value, g_obs.unit)
            ins_uu = convert_insulin_to_uu_ml(ins_obs.value, ins_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if g_mgdl <= 0 or ins_uu <= 0:
            return self._not_calculable([], warnings=["Glucose and insulin must be strictly positive."])

        denom = math.log10(ins_uu) + math.log10(g_mgdl)
        if denom <= 0:
            return self._not_calculable([], warnings=["QUICKI denominator non-positive; verify input values."])

        quicki = 1.0 / denom
        warnings = ["Surrogate insulin sensitivity index; mathematically linked to HOMA-IR."]
        conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
        if g_obs.fasting_status != "yes" or ins_obs.fasting_status != "yes":
            warnings.append("Fasting status was not explicitly confirmed as 'yes'.")
            conf = ConfidenceLevel.LOW_CONFIDENCE.value

        obs_date = max([d for d in (g_obs.observed_at, ins_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(quicki, 4),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={
                "fasting_glucose_mg_dl": round(g_mgdl, 2),
                "fasting_insulin_uu_ml": round(ins_uu, 2),
            },
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=f"QUICKI = 1 / (log10({ins_uu:.2f}) + log10({g_mgdl:.1f})) = {quicki:.4f}.",
            explanation_fr=f"QUICKI = 1 / (log10({ins_uu:.2f}) + log10({g_mgdl:.1f})) = {quicki:.4f}.",
            reference_id=self.metadata.reference_id,
        )


class TyGIndicator(BaseIndicator):
    """Triglyceride-Glucose Index: TyG = ln[(fasting_TG_mg_dL * fasting_glucose_mg_dL) / 2]."""

    metadata = IndicatorMetadata(
        id="tyg",
        name="Triglyceride-Glucose Index (TyG)",
        name_fr="Indice Triglycérides-Glucose (TyG)",
        category="metabolic",
        formula="TyG = ln[(fasting_triglycerides_mg_dL × fasting_glucose_mg_dL) / 2]",
        input_variables=["triglycerides (fasting)", "fasting_glucose"],
        required_units={"triglycerides": "mg/dL (converted from mmol/L)", "fasting_glucose": "mg/dL (converted from mmol/L)"},
        output_unit="index",
        applicable_population="Fasting adults; surrogate marker of insulin resistance when fasting insulin is unavailable.",
        scientific_reference="Simental-Mendía LE, Rodríguez-Morán M, Guerrero-Romero F. The product of fasting glucose and triglycerides as surrogate for identifying insulin resistance in apparently healthy subjects. Metab Syndr Relat Disord. 2008;6(4):299-304. DOI: 10.1089/met.2008.0034.",
        reference_id="simental_tyg_2008",
        validation_status="surrogate_validated",
        limitations=(
            "Surrogate marker requiring fasting triglycerides and fasting glucose. "
            "Cut-offs vary across populations and sexes; lipid-lowering medications (fibrates/statins) alter TyG."
        ),
        limitations_fr=(
            "Marqueur indirect exigeant glycémie et triglycérides à jeun. "
            "Les seuils varient selon les populations et les traitements hypolipémiants modifient la valeur."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires fasting triglycerides and fasting glucose.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        tg_obs = ctx.get_obs("triglycerides")
        g_obs = ctx.get_obs("fasting_glucose")
        missing = [k for k, o in [("triglycerides", tg_obs), ("fasting_glucose", g_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        if tg_obs.fasting_status == "no" or g_obs.fasting_status == "no":
            return self._not_calculable(
                [],
                warnings=["Non-fasting triglycerides or glucose cannot be used in TyG index."],
            )

        try:
            tg_mgdl = convert_triglycerides_to_mg_dl(tg_obs.value, tg_obs.unit)
            g_mgdl = convert_glucose_to_mg_dl(g_obs.value, g_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if tg_mgdl <= 0 or g_mgdl <= 0:
            return self._not_calculable([], warnings=["Triglycerides and glucose must be strictly positive."])

        tyg = math.log((tg_mgdl * g_mgdl) / 2.0)
        warnings = ["Surrogate marker of insulin resistance; interpret alongside HbA1c and clinical context."]
        conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
        if tg_obs.fasting_status != "yes" or g_obs.fasting_status != "yes":
            warnings.append("Fasting status was not explicitly confirmed as 'yes' for both inputs.")
            conf = ConfidenceLevel.LOW_CONFIDENCE.value

        obs_date = max([d for d in (tg_obs.observed_at, g_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(tyg, 3),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={
                "triglycerides_mg_dl": round(tg_mgdl, 2),
                "fasting_glucose_mg_dl": round(g_mgdl, 2),
            },
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=f"TyG = ln(({tg_mgdl:.1f} × {g_mgdl:.1f}) / 2) = {tyg:.3f}.",
            explanation_fr=f"TyG = ln(({tg_mgdl:.1f} × {g_mgdl:.1f}) / 2) = {tyg:.3f}.",
            reference_id=self.metadata.reference_id,
        )
