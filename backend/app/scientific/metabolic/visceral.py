"""Surrogate visceral adiposity indicators: VAI (Amato et al. 2010) and LAP (Kahn 2005).

Both are explicitly documented as biochemical-anthropometric surrogate indices,
NOT direct imaging measurements of visceral adipose tissue (MRI/CT).
"""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import (
    UnitConversionError,
    convert_cholesterol_to_mmol_l,
    convert_length_to_cm,
    convert_length_to_m,
    convert_mass_to_kg,
    convert_triglycerides_to_mmol_l,
)
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)


class LAPIndicator(BaseIndicator):
    """Lipid Accumulation Product (Kahn 2005):
    Male:   LAP = (WC_cm - 65) * TG_mmol_L  (requires WC_cm > 65)
    Female: LAP = (WC_cm - 58) * TG_mmol_L  (requires WC_cm > 58)
    """

    metadata = IndicatorMetadata(
        id="lap",
        name="Lipid Accumulation Product (LAP)",
        name_fr="Produit d'Accumulation Lipidique (LAP)",
        category="metabolic",
        formula="Male: (waist_cm - 65) × TG_mmol_L; Female: (waist_cm - 58) × TG_mmol_L",
        input_variables=["waist_circumference", "triglycerides (fasting)", "biological_sex"],
        required_units={"waist_circumference": "cm", "triglycerides": "mmol/L"},
        output_unit="cm·mmol/L",
        applicable_population="Adults with male/female biological sex and waist circumference strictly above sex-specific minimum (65 cm men, 58 cm women).",
        scientific_reference="Kahn HS. The 'lipid accumulation product' performs better than the body mass index for recognizing cardiovascular risk: a population-based comparison. BMC Cardiovasc Disord. 2005;5:26. DOI: 10.1186/1471-2261-5-26.",
        reference_id="kahn_lap_2005",
        validation_status="surrogate_validated",
        limitations=(
            "Surrogate index of lipid overaccumulation — NOT a direct measurement of visceral adipose tissue. "
            "Requires fasting triglycerides. Undefined/out-of-domain when waist <= 65 cm (male) or <= 58 cm (female)."
        ),
        limitations_fr=(
            "Indice indirect d'accumulation lipidique, NON une mesure directe du tissu adipeux viscéral. "
            "Nécessite des triglycérides à jeun ; hors domaine si tour de taille <= 65 cm (H) ou <= 58 cm (F)."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires waist circumference, fasting triglycerides, and biological sex (male/female).",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        wc_obs = ctx.get_obs("waist_circumference")
        tg_obs = ctx.get_obs("triglycerides")
        missing = []
        if wc_obs is None:
            missing.append("waist_circumference")
        if tg_obs is None:
            missing.append("triglycerides")
        if ctx.biological_sex not in {"male", "female"}:
            missing.append("biological_sex (male/female)")
        if missing:
            return self._not_calculable(missing)

        if tg_obs.fasting_status == "no":
            return self._not_calculable(
                [],
                warnings=["Triglycerides marked as non-fasting; LAP requires fasting triglycerides."],
            )

        try:
            wc_cm = convert_length_to_cm(wc_obs.value, wc_obs.unit)
            tg_mmol = convert_triglycerides_to_mmol_l(tg_obs.value, tg_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if tg_mmol <= 0:
            return self._not_calculable([], warnings=["Triglycerides must be positive."])

        min_wc = 65.0 if ctx.biological_sex == "male" else 58.0
        if wc_cm <= min_wc:
            return self._not_calculable(
                [],
                warnings=[
                    f"Out of domain for {ctx.biological_sex} LAP: waist circumference ({wc_cm:.1f} cm) <= {min_wc:.0f} cm. "
                    "Negative or zero LAP values are mathematically invalid in Kahn (2005)."
                ],
                explanation_en=f"Waist circumference ({wc_cm:.1f} cm) is at or below the domain minimum ({min_wc:.0f} cm) for LAP.",
                explanation_fr=f"Le tour de taille ({wc_cm:.1f} cm) est inférieur ou égal au minimum du domaine ({min_wc:.0f} cm) pour le LAP.",
            )

        warnings = [
            "Surrogate index of central lipid accumulation; not a direct measurement of visceral adipose tissue."
        ]
        conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
        if tg_obs.fasting_status != "yes":
            warnings.append("Fasting status for triglycerides was not explicitly confirmed as 'yes'.")
            conf = ConfidenceLevel.LOW_CONFIDENCE.value

        lap = (wc_cm - min_wc) * tg_mmol
        obs_date = max([d for d in (wc_obs.observed_at, tg_obs.observed_at) if d is not None], default=None)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(lap, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={
                "waist_cm": round(wc_cm, 2),
                "triglycerides_mmol_l": round(tg_mmol, 3),
                "biological_sex": ctx.biological_sex,
            },
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=f"LAP ({ctx.biological_sex}) = ({wc_cm:.1f} - {min_wc:.0f}) × {tg_mmol:.2f} mmol/L = {lap:.2f}.",
            explanation_fr=f"LAP ({ctx.biological_sex}) = ({wc_cm:.1f} - {min_wc:.0f}) × {tg_mmol:.2f} mmol/L = {lap:.2f}.",
            reference_id=self.metadata.reference_id,
        )


class VAIIndicator(BaseIndicator):
    """Visceral Adiposity Index (Amato et al. 2010):
    Male:   VAI = (WC_cm / (39.68 + 1.88 * BMI)) * (TG_mmol / 1.03) * (1.31 / HDL_mmol)
    Female: VAI = (WC_cm / (36.58 + 1.89 * BMI)) * (TG_mmol / 0.81) * (1.52 / HDL_mmol)
    """

    metadata = IndicatorMetadata(
        id="vai",
        name="Visceral Adiposity Index (VAI)",
        name_fr="Indice d'Adiposité Viscérale (VAI)",
        category="metabolic",
        formula=(
            "Male: (WC_cm / (39.68 + 1.88×BMI)) × (TG_mmol/1.03) × (1.31/HDL_mmol); "
            "Female: (WC_cm / (36.58 + 1.89×BMI)) × (TG_mmol/0.81) × (1.52/HDL_mmol)"
        ),
        input_variables=["waist_circumference", "weight", "height", "triglycerides (fasting)", "hdl_cholesterol", "biological_sex"],
        required_units={
            "waist_circumference": "cm",
            "weight": "kg",
            "height": "m",
            "triglycerides": "mmol/L",
            "hdl_cholesterol": "mmol/L",
        },
        output_unit="index",
        applicable_population="Caucasian/European adults (Amato et al. 2010; age-stratified cut-offs in Amato et al. 2011). Not validated in severe hypertriglyceridemia (> 3.15 mmol/L) or morbid obesity.",
        scientific_reference="Amato MC, Giordano C, Galia M, et al. Visceral Adiposity Index: a reliable indicator of visceral fat function associated with cardiometabolic risk. Diabetes Care. 2010;33(4):920-922. DOI: 10.2337/dc09-1825.",
        reference_id="amato_vai_2010",
        validation_status="surrogate_validated",
        limitations=(
            "Surrogate index of visceral adipose dysfunction — NOT a direct anatomical measurement of visceral fat. "
            "Derived in a Sicilian/Caucasian adult cohort; requires fasting lipids and binary biological sex."
        ),
        limitations_fr=(
            "Indice indirect de dysfonction adipeuse viscérale, NON une mesure directe de la graisse viscérale. "
            "Nécessite un bilan lipidique à jeun et le sexe biologique."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires waist circumference, weight, height, fasting triglycerides, HDL cholesterol, and biological sex.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        wc_obs = ctx.get_obs("waist_circumference")
        w_obs = ctx.get_obs("weight")
        h_obs = ctx.get_obs("height")
        tg_obs = ctx.get_obs("triglycerides")
        hdl_obs = ctx.get_obs("hdl_cholesterol")
        missing = [
            k
            for k, o in [
                ("waist_circumference", wc_obs),
                ("weight", w_obs),
                ("height", h_obs),
                ("triglycerides", tg_obs),
                ("hdl_cholesterol", hdl_obs),
            ]
            if o is None
        ]
        if ctx.biological_sex not in {"male", "female"}:
            missing.append("biological_sex (male/female)")
        if missing:
            return self._not_calculable(missing)

        if tg_obs.fasting_status == "no":
            return self._not_calculable(
                [],
                warnings=["Triglycerides marked as non-fasting; VAI requires fasting triglycerides."],
            )

        try:
            wc_cm = convert_length_to_cm(wc_obs.value, wc_obs.unit)
            w_kg = convert_mass_to_kg(w_obs.value, w_obs.unit)
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
            tg_mmol = convert_triglycerides_to_mmol_l(tg_obs.value, tg_obs.unit)
            hdl_mmol = convert_cholesterol_to_mmol_l(hdl_obs.value, hdl_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if wc_cm <= 0 or w_kg <= 0 or h_m <= 0 or tg_mmol <= 0 or hdl_mmol <= 0:
            return self._not_calculable([], warnings=["All inputs for VAI must be strictly positive."])

        bmi = w_kg / (h_m ** 2)
        if ctx.biological_sex == "male":
            vai = (wc_cm / (39.68 + 1.88 * bmi)) * (tg_mmol / 1.03) * (1.31 / hdl_mmol)
        else:
            vai = (wc_cm / (36.58 + 1.89 * bmi)) * (tg_mmol / 0.81) * (1.52 / hdl_mmol)

        warnings = [
            "Surrogate index of visceral fat dysfunction; not a direct MRI/CT visceral adipose tissue measurement."
        ]
        conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
        if tg_obs.fasting_status != "yes":
            warnings.append("Fasting status for triglycerides was not explicitly confirmed as 'yes'.")
            conf = ConfidenceLevel.LOW_CONFIDENCE.value
        if tg_mmol > 3.15:
            warnings.append(
                "Triglycerides > 3.15 mmol/L (> 279 mg/dL): Amato et al. caution against VAI use in severe hypertriglyceridemia."
            )
            conf = ConfidenceLevel.LOW_CONFIDENCE.value

        obs_date = max(
            [d for d in (wc_obs.observed_at, tg_obs.observed_at, hdl_obs.observed_at) if d is not None],
            default=None,
        )
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(vai, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={
                "waist_cm": round(wc_cm, 2),
                "bmi": round(bmi, 2),
                "triglycerides_mmol_l": round(tg_mmol, 3),
                "hdl_mmol_l": round(hdl_mmol, 3),
                "biological_sex": ctx.biological_sex,
            },
            warnings=warnings,
            observation_date=obs_date,
            explanation_en=f"VAI ({ctx.biological_sex}) = {vai:.2f} (surrogate index).",
            explanation_fr=f"VAI ({ctx.biological_sex}) = {vai:.2f} (indice indirect).",
            reference_id=self.metadata.reference_id,
        )
