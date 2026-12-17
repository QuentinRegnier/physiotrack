"""Skeletal Muscle Indices (SMI_height, SMI_pct) and Appendicular Lean Mass Index (ALMI).

Explicitly distinguishes different definitions under separate canonical IDs:
- smi_height: Skeletal Muscle Mass (kg) / height^2 (m^2)
- smi_pct: (Skeletal Muscle Mass (kg) / total body weight (kg)) * 100 (%)
- almi: Appendicular Lean Mass (kg) / height^2 (m^2) (EWGSOP2 sarcopenia reference)
"""

from __future__ import annotations

from app.core.constants import ConfidenceLevel
from app.core.units import UnitConversionError, convert_length_to_m, convert_mass_to_kg
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)

CLINICAL_IMAGING_METHODS = {"dxa", "mri", "ct"}


class SMIHeightIndicator(BaseIndicator):
    """Height-adjusted Skeletal Muscle Index: SMI_height = SMM_kg / height_m^2."""

    metadata = IndicatorMetadata(
        id="smi_height",
        name="Skeletal Muscle Index — Height-Adjusted (SMM/h²)",
        name_fr="Indice de Masse Musculaire Squelettique — Ajusté à la Taille (SMM/h²)",
        category="body_composition",
        formula="SMI_height = skeletal_muscle_mass_kg / (height_m ^ 2)",
        input_variables=["skeletal_muscle_mass", "height"],
        required_units={"skeletal_muscle_mass": "kg", "height": "m"},
        output_unit="kg/m²",
        applicable_population="Adults; distinct from ALMI (appendicular lean mass / h²). BIA and DXA values are not interchangeable.",
        scientific_reference="Janssen I, Baumgartner RN, Ross R, Rosenberg IH, Roubenoff R. Am J Epidemiol. 2004;159(4):413-421. DOI: 10.1093/aje/kwh058.",
        reference_id="janssen_smi_2004",
        validation_status="validated",
        limitations=(
            "Uses total skeletal muscle mass (SMM), not appendicular lean mass (ALM). "
            "Consumer BIA scales estimate SMM via proprietary equations and should be tracked primarily for longitudinal trends."
        ),
        limitations_fr=(
            "Utilise la masse musculaire squelettique totale (SMM) et non la masse maigre appendiculaire (ALM). "
            "Les balances BIA utilisent des équations propriétaires."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires skeletal muscle mass and standing height.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        smm_obs = ctx.get_obs("skeletal_muscle_mass")
        h_obs = ctx.get_obs("height")
        missing = [k for k, o in [("skeletal_muscle_mass", smm_obs), ("height", h_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        try:
            smm_kg = convert_mass_to_kg(smm_obs.value, smm_obs.unit)
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if smm_kg <= 0 or h_m <= 0:
            return self._not_calculable([], warnings=["Skeletal muscle mass and height must be positive."])

        smi = smm_kg / (h_m ** 2)
        warnings = []
        conf = ConfidenceLevel.HIGH_CONFIDENCE.value
        if smm_obs.method not in CLINICAL_IMAGING_METHODS:
            conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
            warnings.append(
                f"SMM derived from '{smm_obs.method or 'unknown'}' (device estimate, not directly equivalent to MRI/DXA)."
            )
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(smi, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={"skeletal_muscle_mass_kg": round(smm_kg, 2), "height_m": round(h_m, 4)},
            warnings=warnings,
            observation_date=smm_obs.observed_at,
            explanation_en=f"SMI (height-adjusted) = {smm_kg:.2f} kg / ({h_m:.3f} m)² = {smi:.2f} kg/m².",
            explanation_fr=f"SMI (ajusté à la taille) = {smm_kg:.2f} kg / ({h_m:.3f} m)² = {smi:.2f} kg/m².",
            reference_id=self.metadata.reference_id,
        )


class SMIPercentIndicator(BaseIndicator):
    """Weight-adjusted Skeletal Muscle Index: SMI_% = (SMM_kg / weight_kg) * 100 (Janssen et al. 2002)."""

    metadata = IndicatorMetadata(
        id="smi_pct",
        name="Skeletal Muscle Index — % of Body Mass (SMM%)",
        name_fr="Indice de Masse Musculaire Squelettique — % du Poids (SMM%)",
        category="body_composition",
        formula="SMI_% = (skeletal_muscle_mass_kg / weight_kg) × 100",
        input_variables=["skeletal_muscle_mass", "weight"],
        required_units={"skeletal_muscle_mass": "kg", "weight": "kg"},
        output_unit="%",
        applicable_population="Adults; reflects skeletal muscle proportion relative to total body weight.",
        scientific_reference="Janssen I, Heymsfield SB, Ross R. Low relative skeletal muscle mass (sarcopenia) in older persons is associated with functional impairment and physical disability. J Am Geriatr Soc. 2002;50(5):889-896. DOI: 10.1046/j.1532-5415.2002.50216.x.",
        reference_id="janssen_smi_pct_2002",
        validation_status="validated",
        limitations=(
            "Weight-normalized SMI changes when fat mass changes even if absolute muscle mass is constant. "
            "Interpret alongside absolute SMM (kg) and height-adjusted SMI."
        ),
        limitations_fr=(
            "Le SMI en pourcentage du poids varie lorsque la masse grasse change même à masse musculaire constante."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires skeletal muscle mass and compatible body weight.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        smm_obs = ctx.get_obs("skeletal_muscle_mass")
        w_obs = ctx.get_obs("body_comp_weight") or ctx.get_obs("weight")
        missing = [k for k, o in [("skeletal_muscle_mass", smm_obs), ("weight", w_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        try:
            smm_kg = convert_mass_to_kg(smm_obs.value, smm_obs.unit)
            w_kg = convert_mass_to_kg(w_obs.value, w_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if smm_kg <= 0 or w_kg <= 0 or smm_kg > w_kg:
            return self._not_calculable([], warnings=["Invalid skeletal muscle mass or body weight."])

        smi_pct = (smm_kg / w_kg) * 100.0
        warnings = []
        conf = ConfidenceLevel.HIGH_CONFIDENCE.value
        if smm_obs.method not in CLINICAL_IMAGING_METHODS:
            conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
            warnings.append(f"SMM originates from '{smm_obs.method or 'unknown'}' (estimate).")
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(smi_pct, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={"skeletal_muscle_mass_kg": round(smm_kg, 2), "weight_kg": round(w_kg, 2)},
            warnings=warnings,
            observation_date=smm_obs.observed_at,
            explanation_en=f"SMI% = ({smm_kg:.2f} / {w_kg:.2f}) × 100 = {smi_pct:.2f}%.",
            explanation_fr=f"SMI% = ({smm_kg:.2f} / {w_kg:.2f}) × 100 = {smi_pct:.2f}%.",
            reference_id=self.metadata.reference_id,
        )


class ALMIIndicator(BaseIndicator):
    """Appendicular Lean Mass Index: ALMI = ALM_kg / height_m^2 (EWGSOP2 2019)."""

    metadata = IndicatorMetadata(
        id="almi",
        name="Appendicular Lean Mass Index (ALMI)",
        name_fr="Indice de Masse Maigre Appendiculaire (ALMI)",
        category="body_composition",
        formula="ALMI = appendicular_lean_mass_kg / (height_m ^ 2)",
        input_variables=["appendicular_lean_mass", "height"],
        required_units={"appendicular_lean_mass": "kg", "height": "m"},
        output_unit="kg/m²",
        applicable_population="Adults; EWGSOP2 low muscle quantity cut-offs: < 7.0 kg/m² (men), < 5.5 kg/m² (women), primarily DXA-validated.",
        scientific_reference="Cruz-Jentoft AJ, Bahat G, Bauer J, et al. Sarcopenia: revised European consensus on definition and diagnosis (EWGSOP2). Age Ageing. 2019;48(1):16-31. DOI: 10.1093/ageing/afy169.",
        reference_id="ewgsop2_2019",
        validation_status="validated",
        limitations=(
            "EWGSOP2 cut-offs are calibrated to DXA appendicular lean mass. "
            "Segmental BIA estimates should not be treated as directly equivalent to DXA."
        ),
        limitations_fr=(
            "Les seuils EWGSOP2 sont calibrés sur la DXA. Les estimations BIA segmentaires ne sont pas équivalentes à la DXA."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires appendicular lean mass (sum of arms + legs lean mass) and standing height.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        alm_obs = ctx.get_obs("appendicular_lean_mass")
        h_obs = ctx.get_obs("height")
        missing = [k for k, o in [("appendicular_lean_mass", alm_obs), ("height", h_obs)] if o is None]
        if missing:
            return self._not_calculable(missing)

        try:
            alm_kg = convert_mass_to_kg(alm_obs.value, alm_obs.unit)
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if alm_kg <= 0 or h_m <= 0:
            return self._not_calculable([], warnings=["Appendicular lean mass and height must be positive."])

        almi = alm_kg / (h_m ** 2)
        warnings = []
        conf = ConfidenceLevel.HIGH_CONFIDENCE.value
        if alm_obs.method not in CLINICAL_IMAGING_METHODS:
            conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
            warnings.append("ALMI cut-offs are DXA-derived; non-DXA measurement requires cautious interpretation.")
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(almi, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=conf,
            inputs_used={"appendicular_lean_mass_kg": round(alm_kg, 2), "height_m": round(h_m, 4)},
            warnings=warnings,
            observation_date=alm_obs.observed_at,
            explanation_en=f"ALMI = {alm_kg:.2f} kg / ({h_m:.3f} m)² = {almi:.2f} kg/m².",
            explanation_fr=f"ALMI = {alm_kg:.2f} kg / ({h_m:.3f} m)² = {almi:.2f} kg/m².",
            reference_id=self.metadata.reference_id,
        )
