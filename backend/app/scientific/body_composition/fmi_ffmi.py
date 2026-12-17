"""Fat Mass Index (FMI), Fat-Free Mass Index (FFMI), and compatible FM/FFM derivation."""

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


def _comp_confidence(method: str | None) -> str:
    if method in CLINICAL_IMAGING_METHODS:
        return ConfidenceLevel.HIGH_CONFIDENCE.value
    if method in {"renpho_morphoscan_base", "bia_other", "air_displacement_plethysmography"}:
        return ConfidenceLevel.MODERATE_CONFIDENCE.value
    return ConfidenceLevel.LOW_CONFIDENCE.value


def _resolve_fat_mass_kg(ctx: CalculationContext) -> tuple[float | None, str | None, list[str], dict]:
    """Return (fat_mass_kg, method, warnings, inputs_used) ensuring compatible weight/BF% pairing."""
    fm_obs = ctx.get_obs("fat_mass")
    if fm_obs is not None:
        fm_kg = convert_mass_to_kg(fm_obs.value, fm_obs.unit)
        warnings = []
        if fm_obs.method and fm_obs.method not in CLINICAL_IMAGING_METHODS:
            warnings.append(
                f"Fat mass originates from '{fm_obs.method}' (estimate, not equivalent to DXA/MRI)."
            )
        return fm_kg, fm_obs.method, warnings, {"fat_mass_kg": round(fm_kg, 2), "method": fm_obs.method}

    bf_obs = ctx.get_obs("body_fat_percentage")
    w_obs = ctx.get_obs("body_comp_weight") or ctx.get_obs("weight")
    if bf_obs is None or w_obs is None:
        return None, None, [], {}

    if bf_obs.observed_at and w_obs.observed_at:
        days_apart = abs((bf_obs.observed_at - w_obs.observed_at).total_seconds()) / 86400.0
        if days_apart > 14:
            return (
                None,
                bf_obs.method,
                [
                    f"Weight and body-fat percentage observations are {days_apart:.0f} days apart (>14 days); "
                    "not compatible for deriving fat mass."
                ],
                {},
            )

    w_kg = convert_mass_to_kg(w_obs.value, w_obs.unit)
    bf_pct = float(bf_obs.value)
    if w_kg <= 0 or bf_pct <= 0 or bf_pct >= 90:
        return None, bf_obs.method, ["Incompatible or out-of-range weight / body-fat percentage."], {}

    fm_kg = w_kg * bf_pct / 100.0
    warnings = ["Fat mass derived from compatible weight × body_fat_percentage / 100."]
    if bf_obs.method and bf_obs.method not in CLINICAL_IMAGING_METHODS:
        warnings.append(
            f"Body-fat percentage originates from '{bf_obs.method}' (estimate, not equivalent to DXA/MRI)."
        )
    return (
        fm_kg,
        bf_obs.method,
        warnings,
        {
            "weight_kg": round(w_kg, 2),
            "body_fat_percentage": round(bf_pct, 2),
            "fat_mass_kg_derived": round(fm_kg, 2),
            "method": bf_obs.method,
        },
    )


def _resolve_ffm_kg(ctx: CalculationContext) -> tuple[float | None, str | None, list[str], dict]:
    ffm_obs = ctx.get_obs("fat_free_mass")
    if ffm_obs is not None:
        ffm_kg = convert_mass_to_kg(ffm_obs.value, ffm_obs.unit)
        warnings = []
        if ffm_obs.method and ffm_obs.method not in CLINICAL_IMAGING_METHODS:
            warnings.append(
                f"Fat-free mass originates from '{ffm_obs.method}' (estimate, not equivalent to DXA/MRI)."
            )
        return ffm_kg, ffm_obs.method, warnings, {"fat_free_mass_kg": round(ffm_kg, 2), "method": ffm_obs.method}

    w_obs = ctx.get_obs("body_comp_weight") or ctx.get_obs("weight")
    fm_kg, method, fm_warnings, fm_inputs = _resolve_fat_mass_kg(ctx)
    if w_obs is None or fm_kg is None:
        return None, method, fm_warnings, {}

    w_kg = convert_mass_to_kg(w_obs.value, w_obs.unit)
    ffm_kg = w_kg - fm_kg
    if ffm_kg <= 0:
        return None, method, ["Derived fat-free mass is non-positive; verify inputs."], {}
    warnings = list(fm_warnings)
    warnings.append("Fat-free mass derived as body_weight - fat_mass.")
    inputs = dict(fm_inputs)
    inputs["fat_free_mass_kg_derived"] = round(ffm_kg, 2)
    return ffm_kg, method, warnings, inputs


class FMIIndicator(BaseIndicator):
    """Fat Mass Index: FMI = fat_mass_kg / height_m^2."""

    metadata = IndicatorMetadata(
        id="fmi",
        name="Fat Mass Index (FMI)",
        name_fr="Indice de Masse Grasse (FMI)",
        category="body_composition",
        formula="FMI = fat_mass_kg / (height_m ^ 2)",
        input_variables=["fat_mass (or compatible weight + body_fat_percentage)", "height"],
        required_units={"fat_mass": "kg", "height": "m"},
        output_unit="kg/m²",
        applicable_population="Adults >= 18 years; sex- and method-specific reference percentiles (Schutz et al. 2002; Kelly et al. 2009 NHANES DXA).",
        scientific_reference="VanItallie TB et al. Am J Clin Nutr. 1990;52(6):953-959; Schutz Y, Kyle UU, Pichard C. Int J Obes Relat Metab Disord. 2002;26(7):953-960. DOI: 10.1038/sj.ijo.0802037.",
        reference_id="schutz_fmi_ffmi_2002",
        validation_status="validated",
        limitations=(
            "Accuracy directly depends on the body-composition method. BIA estimates are sensitive to hydration "
            "and are not interchangeable with DXA or MRI."
        ),
        limitations_fr=(
            "La précision dépend directement de la méthode (BIA vs DXA/IRM). Les estimations par impédancemétrie sont sensibles à l'hydratation."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires standing height and either fat mass or compatible weight + body-fat percentage.",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        h_obs = ctx.get_obs("height")
        if h_obs is None:
            return self._not_calculable(["height"])
        try:
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
            fm_kg, method, warnings, inputs = _resolve_fat_mass_kg(ctx)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if fm_kg is None:
            return self._not_calculable(["fat_mass or (weight + body_fat_percentage)"], warnings=warnings)
        if h_m <= 0:
            return self._not_calculable([], warnings=["Height must be positive."])

        fmi = fm_kg / (h_m ** 2)
        inputs["height_m"] = round(h_m, 4)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(fmi, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=_comp_confidence(method),
            inputs_used=inputs,
            warnings=warnings,
            observation_date=h_obs.observed_at,
            explanation_en=f"FMI = {fm_kg:.2f} kg / ({h_m:.3f} m)² = {fmi:.2f} kg/m².",
            explanation_fr=f"FMI = {fm_kg:.2f} kg / ({h_m:.3f} m)² = {fmi:.2f} kg/m².",
            reference_id=self.metadata.reference_id,
        )


class FFMIIndicator(BaseIndicator):
    """Fat-Free Mass Index: FFMI = fat_free_mass_kg / height_m^2."""

    metadata = IndicatorMetadata(
        id="ffmi",
        name="Fat-Free Mass Index (FFMI)",
        name_fr="Indice de Masse Non Grasse (FFMI)",
        category="body_composition",
        formula="FFMI = fat_free_mass_kg / (height_m ^ 2)",
        input_variables=["fat_free_mass (or compatible weight + fat_mass)", "height"],
        required_units={"fat_free_mass": "kg", "height": "m"},
        output_unit="kg/m²",
        applicable_population="Adults >= 18 years; sex-specific reference intervals (Schutz et al. 2002; GLIM malnutrition cut-offs < 17 men / < 15 women).",
        scientific_reference="Schutz Y, Kyle UU, Pichard C. Int J Obes Relat Metab Disord. 2002;26(7):953-960. DOI: 10.1038/sj.ijo.0802037; Cederholm T et al. GLIM Criteria, Clin Nutr. 2019;38(1):1-9.",
        reference_id="schutz_fmi_ffmi_2002",
        validation_status="validated",
        limitations=(
            "Fat-free mass includes skeletal muscle, organs, bone mineral, and body water. "
            "BIA-derived FFM reflects hydration shifts and should be interpreted longitudinally under standardized conditions."
        ),
        limitations_fr=(
            "La masse non grasse inclut muscles, organes, masse osseuse et eau corporelle. "
            "En BIA, les variations d'hydratation influencent la mesure."
        ),
        calculation_version="1.0.0",
        missing_data_requirements="Requires standing height and fat-free mass (or compatible weight and fat mass / body-fat %).",
    )

    def calculate(self, ctx: CalculationContext) -> IndicatorCalculationOutput:
        h_obs = ctx.get_obs("height")
        if h_obs is None:
            return self._not_calculable(["height"])
        try:
            h_m = convert_length_to_m(h_obs.value, h_obs.unit)
            ffm_kg, method, warnings, inputs = _resolve_ffm_kg(ctx)
        except UnitConversionError as exc:
            return self._not_calculable([], warnings=[str(exc)])

        if ffm_kg is None:
            return self._not_calculable(["fat_free_mass"], warnings=warnings)
        if h_m <= 0:
            return self._not_calculable([], warnings=["Height must be positive."])

        ffmi = ffm_kg / (h_m ** 2)
        inputs["height_m"] = round(h_m, 4)
        return IndicatorCalculationOutput(
            indicator_id=self.metadata.id,
            metadata=self.metadata,
            value=round(ffmi, 2),
            unit=self.metadata.output_unit,
            calculable=True,
            confidence=_comp_confidence(method),
            inputs_used=inputs,
            warnings=warnings,
            observation_date=h_obs.observed_at,
            explanation_en=f"FFMI = {ffm_kg:.2f} kg / ({h_m:.3f} m)² = {ffmi:.2f} kg/m².",
            explanation_fr=f"FFMI = {ffm_kg:.2f} kg / ({h_m:.3f} m)² = {ffmi:.2f} kg/m².",
            reference_id=self.metadata.reference_id,
        )
