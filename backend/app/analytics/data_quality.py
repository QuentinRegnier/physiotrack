"""Dedicated Data Quality Engine.

Detects missing values, invalid units, impossible values, duplicates, contradictory measurements,
outdated observations, incompatible body-composition devices, non-fasting labs in fasting formulas,
and provides a structured 5-dimension uncertainty profile. Never silently modifies or deletes data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from app.core.constants import ConfidenceLevel
from app.core.units import (
    UnitConversionError,
    convert_bp_to_mmhg,
    convert_cholesterol_to_mmol_l,
    convert_glucose_to_mmol_l,
    convert_hba1c_to_percent,
    convert_length_to_cm,
    convert_mass_to_kg,
    convert_triglycerides_to_mmol_l,
)


@dataclass
class DataQualityIssue:
    code: str
    severity: str  # info, warning, error
    category: str  # plausibility, contradiction, fasting, staleness, device_compatibility, duplicate, unit, missing
    variable: str
    message_en: str
    message_fr: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class DataQualityReport:
    overall_confidence: str
    completeness_score: float  # 0..100
    issues: list[DataQualityIssue] = field(default_factory=list)
    uncertainty_dimensions: dict[str, str] = field(default_factory=dict)
    missing_priority_data: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "overall_confidence": self.overall_confidence,
            "completeness_score": round(self.completeness_score, 1),
            "issue_count": len(self.issues),
            "error_count": sum(1 for i in self.issues if i.severity == "error"),
            "warning_count": sum(1 for i in self.issues if i.severity == "warning"),
            "issues": [
                {
                    "code": i.code,
                    "severity": i.severity,
                    "category": i.category,
                    "variable": i.variable,
                    "message_en": i.message_en,
                    "message_fr": i.message_fr,
                    "details": i.details,
                }
                for i in self.issues
            ],
            "uncertainty_dimensions": self.uncertainty_dimensions,
            "missing_priority_data": self.missing_priority_data,
        }


# Physiologically plausible adult bounds (in normalized canonical units)
PLAUSIBILITY_BOUNDS: dict[str, tuple[float, float]] = {
    "weight": (25.0, 350.0),  # kg
    "height": (100.0, 250.0),  # cm
    "waist_circumference": (40.0, 220.0),  # cm
    "hip_circumference": (50.0, 230.0),  # cm
    "systolic_bp": (60.0, 280.0),  # mmHg
    "diastolic_bp": (30.0, 180.0),  # mmHg
    "resting_heart_rate": (28.0, 220.0),  # bpm
    "fasting_glucose": (1.5, 40.0),  # mmol/L
    "hba1c": (3.0, 20.0),  # %
    "total_cholesterol": (1.5, 20.0),  # mmol/L
    "hdl_cholesterol": (0.3, 5.0),  # mmol/L
    "ldl_cholesterol": (0.3, 15.0),  # mmol/L
    "triglycerides": (0.2, 50.0),  # mmol/L
}


def run_data_quality_audit(
    *,
    profile: dict[str, Any],
    measurements: list[dict[str, Any]],
    body_comp_records: list[dict[str, Any]],
    lab_results: list[dict[str, Any]],
    now: datetime | None = None,
) -> DataQualityReport:
    """Audit raw user records without mutating them and generate a structured quality report."""
    now = now or datetime.now(timezone.utc)
    issues: list[DataQualityIssue] = []

    # 1. Check duplicates (same type + same timestamp + same value)
    seen_meas: set[tuple[str, str, float]] = set()
    latest_meas: dict[str, dict[str, Any]] = {}
    for m in sorted(measurements, key=lambda x: x["measured_at"]):
        key = (m["measurement_type"], str(m["measured_at"]), float(m["value"]))
        if key in seen_meas:
            issues.append(
                DataQualityIssue(
                    code="DUPLICATE_MEASUREMENT",
                    severity="warning",
                    category="duplicate",
                    variable=m["measurement_type"],
                    message_en=f"Duplicate {m['measurement_type']} entry detected at {m['measured_at']}.",
                    message_fr=f"Doublon détecté pour {m['measurement_type']} à la date {m['measured_at']}.",
                )
            )
        seen_meas.add(key)
        latest_meas[m["measurement_type"]] = m

    # 2. Plausibility & unit checks on latest measurements
    normalized_values: dict[str, float] = {}
    for mtype, rec in latest_meas.items():
        val, unit = rec["value"], rec["unit"]
        try:
            if mtype == "weight":
                norm = convert_mass_to_kg(val, unit)
            elif mtype in {"height", "waist_circumference", "hip_circumference"}:
                norm = convert_length_to_cm(val, unit)
            elif mtype in {"systolic_bp", "diastolic_bp"}:
                norm = convert_bp_to_mmhg(val, unit)
            else:
                norm = float(val)
            normalized_values[mtype] = norm
            if mtype in PLAUSIBILITY_BOUNDS:
                lo, hi = PLAUSIBILITY_BOUNDS[mtype]
                if norm < lo or norm > hi:
                    issues.append(
                        DataQualityIssue(
                            code="IMPOSSIBLE_OR_EXTREME_VALUE",
                            severity="error",
                            category="plausibility",
                            variable=mtype,
                            message_en=f"{mtype} value ({val} {unit}) is outside physiologically plausible adult bounds ({lo}–{hi}). Verify for transcription error.",
                            message_fr=f"La valeur de {mtype} ({val} {unit}) est hors bornes physiologiques adultes ({lo}–{hi}). Vérifiez une éventuelle erreur de saisie.",
                            details={"value": val, "unit": unit, "bounds": [lo, hi]},
                        )
                    )
        except UnitConversionError as exc:
            issues.append(
                DataQualityIssue(
                    code="INVALID_UNIT",
                    severity="error",
                    category="unit",
                    variable=mtype,
                    message_en=str(exc),
                    message_fr=f"Unité invalide pour {mtype} : {unit}.",
                )
            )

        # Staleness check (> 120 days for anthropometry / BP)
        obs_dt = rec["measured_at"]
        if obs_dt.tzinfo is None:
            obs_dt = obs_dt.replace(tzinfo=timezone.utc)
        age_days = (now - obs_dt).days
        if mtype != "height" and age_days > 120:
            issues.append(
                DataQualityIssue(
                    code="OUTDATED_MEASUREMENT",
                    severity="warning",
                    category="staleness",
                    variable=mtype,
                    message_en=f"Latest {mtype} measurement is {age_days} days old; current physiological status may have changed.",
                    message_fr=f"La dernière mesure de {mtype} date de {age_days} jours ; l'état physiologique actuel peut avoir évolué.",
                    details={"days_old": age_days},
                )
            )

    # 3. Contradictory measurements (BP, lipids, body composition)
    if "systolic_bp" in normalized_values and "diastolic_bp" in normalized_values:
        if normalized_values["systolic_bp"] <= normalized_values["diastolic_bp"]:
            issues.append(
                DataQualityIssue(
                    code="CONTRADICTORY_BP",
                    severity="error",
                    category="contradiction",
                    variable="blood_pressure",
                    message_en="Systolic BP is less than or equal to diastolic BP; likely transcription error.",
                    message_fr="La pression systolique est inférieure ou égale à la diastolique ; probable erreur de saisie.",
                )
            )

    # 4. Body composition device compatibility & internal consistency
    methods_used = {bc.get("method_type") for bc in body_comp_records if bc.get("method_type")}
    if len(methods_used) > 1:
        issues.append(
            DataQualityIssue(
                code="INCOMPATIBLE_BODY_COMP_DEVICES",
                severity="warning",
                category="device_compatibility",
                variable="body_composition",
                message_en=(
                    f"Multiple body-composition methods detected ({', '.join(sorted(methods_used))}). "
                    "Do not compare BIA directly against DXA/MRI without accounting for systematic method differences."
                ),
                message_fr=(
                    f"Plusieurs méthodes de composition corporelle détectées ({', '.join(sorted(methods_used))}). "
                    "Ne comparez pas directement la BIA à la DXA/IRM."
                ),
                details={"methods": sorted(methods_used)},
            )
        )

    if body_comp_records:
        latest_bc = sorted(body_comp_records, key=lambda x: x["measured_at"])[-1]
        if latest_bc.get("method_type") in {"renpho_morphoscan_base", "bia_other"}:
            issues.append(
                DataQualityIssue(
                    code="BIA_ESTIMATE_LIMITATION",
                    severity="info",
                    category="device_compatibility",
                    variable="body_composition",
                    message_en=(
                        "Latest body-composition values come from Bioelectrical Impedance Analysis (BIA). "
                        "BIA values are hydration-sensitive device estimates, best used for standardized longitudinal trends."
                    ),
                    message_fr=(
                        "Les dernières valeurs de composition corporelle proviennent d'une impédancemétrie (BIA). "
                        "Ce sont des estimations sensibles à l'hydratation, utiles surtout en suivi longitudinal standardisé."
                    ),
                )
            )
        wt = latest_bc.get("total_body_mass_kg")
        fm = latest_bc.get("fat_mass_kg")
        ffm = latest_bc.get("fat_free_mass_kg")
        if wt and fm and fm >= wt:
            issues.append(
                DataQualityIssue(
                    code="CONTRADICTORY_BODY_COMP",
                    severity="error",
                    category="contradiction",
                    variable="fat_mass",
                    message_en="Recorded fat mass equals or exceeds total body mass.",
                    message_fr="La masse grasse enregistrée est supérieure ou égale au poids total.",
                )
            )
        if wt and fm and ffm and abs((fm + ffm) - wt) > 2.5:
            issues.append(
                DataQualityIssue(
                    code="BODY_COMP_SUM_MISMATCH",
                    severity="warning",
                    category="contradiction",
                    variable="body_composition",
                    message_en=f"Fat mass ({fm:.1f} kg) + fat-free mass ({ffm:.1f} kg) differs from total body mass ({wt:.1f} kg) by > 2.5 kg.",
                    message_fr=f"Masse grasse ({fm:.1f} kg) + masse non grasse ({ffm:.1f} kg) diffère du poids total ({wt:.1f} kg) de plus de 2,5 kg.",
                )
            )

    # 5. Laboratory results: units, plausibility, staleness, fasting status, HDL > TC
    latest_labs: dict[str, dict[str, Any]] = {}
    for lab in sorted(lab_results, key=lambda x: x["collected_at"]):
        latest_labs[lab["marker_code"]] = lab

    norm_labs: dict[str, float] = {}
    for code, rec in latest_labs.items():
        val, unit = rec["value"], rec["unit"]
        try:
            if code == "fasting_glucose":
                norm = convert_glucose_to_mmol_l(val, unit)
            elif code == "hba1c":
                norm = convert_hba1c_to_percent(val, unit)
            elif code in {"total_cholesterol", "hdl_cholesterol", "ldl_cholesterol", "non_hdl_cholesterol"}:
                norm = convert_cholesterol_to_mmol_l(val, unit)
            elif code == "triglycerides":
                norm = convert_triglycerides_to_mmol_l(val, unit)
            else:
                norm = float(val)
            norm_labs[code] = norm
            if code in PLAUSIBILITY_BOUNDS:
                lo, hi = PLAUSIBILITY_BOUNDS[code]
                if norm < lo or norm > hi:
                    issues.append(
                        DataQualityIssue(
                            code="IMPOSSIBLE_LAB_VALUE",
                            severity="error",
                            category="plausibility",
                            variable=code,
                            message_en=f"Lab marker {code} ({val} {unit}) falls outside plausible range ({lo}–{hi}). Verify units and transcription.",
                            message_fr=f"Le marqueur {code} ({val} {unit}) est hors bornes plausibles ({lo}–{hi}). Vérifiez les unités.",
                        )
                    )
        except UnitConversionError as exc:
            issues.append(
                DataQualityIssue(
                    code="INVALID_LAB_UNIT",
                    severity="error",
                    category="unit",
                    variable=code,
                    message_en=str(exc),
                    message_fr=f"Unité biologique non prise en charge pour {code} : {unit}.",
                )
            )

        if code in {"fasting_glucose", "fasting_insulin", "triglycerides"}:
            if rec.get("fasting_status") == "no":
                issues.append(
                    DataQualityIssue(
                        code="NON_FASTING_LAB",
                        severity="warning",
                        category="fasting",
                        variable=code,
                        message_en=f"{code} was recorded as non-fasting; fasting-dependent indices (HOMA-IR, QUICKI, TyG, VAI, LAP) exclude it.",
                        message_fr=f"{code} a été mesuré non à jeun ; les indices exigeant le jeûne (HOMA-IR, QUICKI, TyG, VAI, LAP) l'excluent.",
                    )
                )
            elif rec.get("fasting_status") in {"not_provided", "unknown", None}:
                issues.append(
                    DataQualityIssue(
                        code="UNCONFIRMED_FASTING",
                        severity="info",
                        category="fasting",
                        variable=code,
                        message_en=f"Fasting status is not confirmed for {code}; insulin-resistance surrogates carry reduced confidence.",
                        message_fr=f"Le statut de jeûne n'est pas confirmé pour {code} ; la confiance des indices associés est réduite.",
                    )
                )

        obs_dt = rec["collected_at"]
        if obs_dt.tzinfo is None:
            obs_dt = obs_dt.replace(tzinfo=timezone.utc)
        age_days = (now - obs_dt).days
        if age_days > 365:
            issues.append(
                DataQualityIssue(
                    code="OUTDATED_LAB",
                    severity="warning",
                    category="staleness",
                    variable=code,
                    message_en=f"Latest {code} lab result is {age_days} days old (> 1 year).",
                    message_fr=f"Le dernier résultat de {code} date de {age_days} jours (> 1 an).",
                    details={"days_old": age_days},
                )
            )

    if "total_cholesterol" in norm_labs and "hdl_cholesterol" in norm_labs:
        if norm_labs["hdl_cholesterol"] > norm_labs["total_cholesterol"]:
            issues.append(
                DataQualityIssue(
                    code="CONTRADICTORY_LIPIDS",
                    severity="error",
                    category="contradiction",
                    variable="lipid_profile",
                    message_en="HDL cholesterol exceeds total cholesterol; check units or transcription.",
                    message_fr="Le HDL-cholestérol dépasse le cholestérol total ; vérifiez les unités.",
                )
            )

    # 6. Priority missing data classification (context-driven, never blindly ordering every test)
    missing_priority: list[dict[str, str]] = []
    core_checks = [
        (
            "height",
            bool(profile.get("height_cm") or "height" in latest_meas),
            "high",
            "Required for BMI, WHtR, BRI, RFM, FMI, FFMI, and target composition modeling.",
            "Indispensable pour IMC, WHtR, BRI, RFM, FMI, FFMI et la modélisation des cibles.",
        ),
        (
            "weight",
            "weight" in latest_meas or bool(body_comp_records),
            "high",
            "Required for BMI, ABSI, body-composition mass separation, and longitudinal trends.",
            "Indispensable pour l'IMC, l'ABSI, la composition corporelle et le suivi longitudinal.",
        ),
        (
            "waist_circumference",
            "waist_circumference" in latest_meas,
            "high",
            "Key direct anthropometric indicator of central adiposity (WHtR, BRI, RFM, VAI, LAP).",
            "Indicateur anthropométrique clé de l'adiposité centrale (WHtR, BRI, RFM, VAI, LAP).",
        ),
        (
            "biological_sex",
            profile.get("biological_sex") in {"male", "female"},
            "high",
            "Needed for sex-specific scientific equations (RFM, VAI, LAP, SCORE2, WHO WHR/WC thresholds).",
            "Nécessaire aux équations spécifiques au sexe biologique (RFM, VAI, LAP, SCORE2, seuils OMS).",
        ),
        (
            "blood_pressure",
            "systolic_bp" in latest_meas and "diastolic_bp" in latest_meas,
            "high",
            "Core cardiovascular vital sign needed for hemodynamic status, combined cardiometabolic alerts, and SCORE2.",
            "Paramètre cardiovasculaire essentiel pour le statut hémodynamique, les alertes combinées et SCORE2.",
        ),
        (
            "body_composition",
            bool(body_comp_records),
            "medium",
            "Distinguishes fat mass from fat-free/skeletal muscle mass so targets prioritize lean-mass preservation.",
            "Distingue masse grasse et masse maigre/musculaire pour préserver la masse maigre dans les cibles.",
        ),
        (
            "glycemic_panel (HbA1c / fasting glucose)",
            "hba1c" in latest_labs or "fasting_glucose" in latest_labs,
            "medium",
            "Clarifies glycemic status; can be discussed with a healthcare professional during routine blood work.",
            "Éclaire le profil glycémique ; à discuter avec un professionnel de santé lors d'un bilan.",
        ),
        (
            "lipid_profile (TC, HDL, TG, LDL)",
            {"total_cholesterol", "hdl_cholesterol", "triglycerides"}.issubset(set(latest_labs.keys())),
            "medium",
            "Enables Non-HDL-C, atherogenic ratios, SCORE2, and cardiometabolic cluster evaluation.",
            "Permet le calcul du Non-HDL-C, des ratios lipidiques, de SCORE2 et des alertes cardiométaboliques.",
        ),
    ]
    present_count = 0
    for key, is_present, priority, why_en, why_fr in core_checks:
        if is_present:
            present_count += 1
        else:
            missing_priority.append(
                {
                    "variable": key,
                    "priority": priority,
                    "reason_en": why_en,
                    "reason_fr": why_fr,
                }
            )

    completeness = (present_count / len(core_checks)) * 100.0
    error_count = sum(1 for i in issues if i.severity == "error")
    warning_count = sum(1 for i in issues if i.severity == "warning")

    if error_count > 0:
        overall_conf = ConfidenceLevel.LOW_CONFIDENCE.value
    elif completeness < 40:
        overall_conf = ConfidenceLevel.INSUFFICIENT_DATA.value
    elif completeness >= 75 and warning_count <= 1:
        overall_conf = ConfidenceLevel.HIGH_CONFIDENCE.value
    elif completeness >= 50:
        overall_conf = ConfidenceLevel.MODERATE_CONFIDENCE.value
    else:
        overall_conf = ConfidenceLevel.LOW_CONFIDENCE.value

    uncertainty_dimensions = {
        "measurement_uncertainty": (
            "Errors detected in raw inputs — verify flagged measurements before relying on derived metrics."
            if error_count > 0
            else "Standard anthropometric/cuff variability applies; use standardized morning conditions."
        ),
        "device_uncertainty": (
            "Body composition relies on BIA estimates (hydration-sensitive, not interchangeable with DXA/MRI)."
            if any(bc.get("method_type") in {"renpho_morphoscan_base", "bia_other"} for bc in body_comp_records)
            else (
                "Clinical imaging (DXA/MRI/CT) recorded."
                if any(bc.get("method_type") in {"dxa", "mri", "ct"} for bc in body_comp_records)
                else "No direct body-composition device measurements recorded."
            )
        ),
        "model_uncertainty": (
            "Surrogate indices (RFM, BRI, VAI, LAP, HOMA-IR, TyG) and population risk models (SCORE2) carry inherent population-to-individual variance."
        ),
        "reference_population_uncertainty": (
            f"Reference population configured as '{profile.get('ethnicity_reference', 'not_provided')}' / region '{profile.get('european_risk_region', 'not_provided')}'; "
            "cut-offs derived mainly from European/North American cohorts where not ethnicity-adjusted."
        ),
        "missing_data_uncertainty": (
            f"{len(missing_priority)} key physiological domain(s) currently unavailable ({completeness:.0f}% core completeness)."
        ),
    }

    return DataQualityReport(
        overall_confidence=overall_conf,
        completeness_score=completeness,
        issues=issues,
        uncertainty_dimensions=uncertainty_dimensions,
        missing_priority_data=missing_priority,
    )
