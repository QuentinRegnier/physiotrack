"""Multi-Objective Personalized Physiological Target Optimization Engine.

Core principles:
1. Never uses simplistic BMI-only or height-minus-100 ideal weight formulas.
2. Represents physiology as state vector X = [FM, FFM, VAT, SMM, WC, BP, GLU, HbA1c, LIPIDS, FUNCTION].
3. Prioritizes medical safety & lean-mass preservation constraints over lower scale weight.
4. Generates a Pareto frontier highlighting trade-offs between adiposity reduction and lean-mass preservation.
5. Refuses to fabricate targets when essential inputs are missing ('Insufficient data to estimate a reliable personalized target.').
6. Quantifies uncertainty honestly based on actual measurement modality (DXA/MRI vs BIA vs anthropometric RFM).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from app.core.constants import ConfidenceLevel
from app.optimization.forbes import compute_forbes_projection


@dataclass
class OptimizationOutput:
    status: str  # feasible, insufficient_data, constrained
    confidence_level: str
    summary_message_en: str
    summary_message_fr: str
    current_state_vector: dict[str, Any]
    weight_range: dict[str, Any] | None = None
    body_composition_targets: dict[str, Any] | None = None
    pareto_frontier: list[dict[str, Any]] = field(default_factory=list)
    forbes_projection: dict[str, Any] | None = None
    uncertainty_analysis: dict[str, Any] = field(default_factory=dict)
    missing_inputs: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)


def _compute_pareto_non_dominated(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Filter candidate target points to the Pareto-efficient frontier.

    Objectives (both minimized):
      f1 = fmi_target_distance (distance to favorable FMI reference midpoint)
      f2 = lean_loss_kg (max(0, current_ffm - candidate_ffm))
    """
    non_dominated: list[dict[str, Any]] = []
    for i, a in enumerate(candidates):
        dominated = False
        for j, b in enumerate(candidates):
            if i == j:
                continue
            b_better_or_eq = (
                b["obj_adiposity_distance"] <= a["obj_adiposity_distance"] + 1e-9
                and b["obj_lean_loss_kg"] <= a["obj_lean_loss_kg"] + 1e-9
                and b["obj_feasibility_gap"] <= a["obj_feasibility_gap"] + 1e-9
            )
            b_strictly_better = (
                b["obj_adiposity_distance"] < a["obj_adiposity_distance"] - 1e-9
                or b["obj_lean_loss_kg"] < a["obj_lean_loss_kg"] - 1e-9
                or b["obj_feasibility_gap"] < a["obj_feasibility_gap"] - 1e-9
            )
            if b_better_or_eq and b_strictly_better:
                dominated = True
                break
        if not dominated:
            non_dominated.append(a)
    non_dominated.sort(key=lambda x: x["target_weight_kg"])
    return non_dominated


def run_target_optimization(
    *,
    sex: str,
    age_years: float | None,
    height_cm: float | None,
    weight_kg: float | None,
    waist_cm: float | None,
    fat_mass_kg: float | None,
    fat_free_mass_kg: float | None,
    body_fat_pct: float | None,
    skeletal_muscle_mass_kg: float | None,
    visceral_adipose_estimate: float | None,
    body_comp_method: str | None,
    rfm_pct: float | None,
    systolic_bp: float | None,
    diastolic_bp: float | None,
    fasting_glucose_mmol: float | None,
    hba1c_pct: float | None,
    non_hdl_mmol: float | None,
    triglycerides_mmol: float | None,
    hdl_mmol: float | None,
    vo2max: float | None = None,
    grip_strength: float | None = None,
) -> OptimizationOutput:
    """Estimate a personalized, composition-aware physiological target region and Pareto frontier."""

    # Build transparent state vector X = [FM, FFM, VAT, SMM, WC, BP, GLU, HbA1c, LIPIDS, FUNCTION]
    state_vector = {
        "FM_kg": round(fat_mass_kg, 2) if fat_mass_kg is not None else None,
        "FFM_kg": round(fat_free_mass_kg, 2) if fat_free_mass_kg is not None else None,
        "VAT_estimate": round(visceral_adipose_estimate, 2) if visceral_adipose_estimate is not None else None,
        "SMM_kg": round(skeletal_muscle_mass_kg, 2) if skeletal_muscle_mass_kg is not None else None,
        "WC_cm": round(waist_cm, 1) if waist_cm is not None else None,
        "BP_mmHg": f"{systolic_bp:.0f}/{diastolic_bp:.0f}" if (systolic_bp and diastolic_bp) else None,
        "GLU_mmol_L": round(fasting_glucose_mmol, 2) if fasting_glucose_mmol is not None else None,
        "HbA1c_pct": round(hba1c_pct, 2) if hba1c_pct is not None else None,
        "LIPIDS_mmol_L": {
            "non_hdl": round(non_hdl_mmol, 2) if non_hdl_mmol is not None else None,
            "triglycerides": round(triglycerides_mmol, 2) if triglycerides_mmol is not None else None,
            "hdl": round(hdl_mmol, 2) if hdl_mmol is not None else None,
        },
        "FUNCTION": {
            "vo2max": vo2max,
            "grip_strength": grip_strength,
        },
    }

    missing: list[str] = []
    if height_cm is None or height_cm <= 0:
        missing.append("height")
    if weight_kg is None or weight_kg <= 0:
        missing.append("weight")
    if sex not in {"male", "female"}:
        missing.append("biological_sex (male/female)")

    # Determine best available FM / FFM source without manufacturing precision
    est_fm = fat_mass_kg
    est_ffm = fat_free_mass_kg
    comp_source = body_comp_method or "direct_comp"
    bf_uncertainty_pct = 1.5  # DXA/MRI baseline

    if est_fm is None and weight_kg is not None and body_fat_pct is not None:
        est_fm = weight_kg * body_fat_pct / 100.0
    if est_ffm is None and weight_kg is not None and est_fm is not None:
        est_ffm = weight_kg - est_fm

    if est_fm is not None and est_ffm is not None:
        if body_comp_method in {"dxa", "mri", "ct"}:
            bf_uncertainty_pct = 1.5
            base_confidence = ConfidenceLevel.HIGH_CONFIDENCE
        elif body_comp_method in {"renpho_morphoscan_base", "bia_other", "air_displacement_plethysmography"}:
            bf_uncertainty_pct = 3.5
            base_confidence = ConfidenceLevel.MODERATE_CONFIDENCE
        else:
            bf_uncertainty_pct = 4.0
            base_confidence = ConfidenceLevel.MODERATE_CONFIDENCE
    elif weight_kg is not None and rfm_pct is not None and 5.0 < rfm_pct < 70.0:
        # Fallback to validated RFM anthropometric estimate — explicitly flagged as low confidence
        est_fm = weight_kg * (rfm_pct / 100.0)
        est_ffm = weight_kg - est_fm
        comp_source = "rfm_anthropometric_estimate"
        bf_uncertainty_pct = 4.8
        base_confidence = ConfidenceLevel.LOW_CONFIDENCE
        missing.append("direct_body_composition (BIA or DXA recommended to narrow uncertainty)")
    else:
        missing.append("body_composition (fat_mass/fat_free_mass or waist_circumference for RFM)")
        return OptimizationOutput(
            status="insufficient_data",
            confidence_level=ConfidenceLevel.INSUFFICIENT_DATA.value,
            summary_message_en="Insufficient data to estimate a reliable personalized target.",
            summary_message_fr="Données insuffisantes pour estimer une cible physiologique personnalisée fiable.",
            current_state_vector=state_vector,
            missing_inputs=missing,
            uncertainty_analysis={
                "confidence_level": ConfidenceLevel.INSUFFICIENT_DATA.value,
                "reason": "Missing foundational inputs required to separate fat mass from fat-free mass.",
            },
            limitations=[
                "PhysioTrack refuses to generate arbitrary BMI-only or height-minus-100 ideal weight targets when body composition cannot be estimated."
            ],
        )

    if any(k in missing for k in ("height", "weight", "biological_sex (male/female)")):
        return OptimizationOutput(
            status="insufficient_data",
            confidence_level=ConfidenceLevel.INSUFFICIENT_DATA.value,
            summary_message_en="Insufficient data to estimate a reliable personalized target.",
            summary_message_fr="Données insuffisantes pour estimer une cible physiologique personnalisée fiable.",
            current_state_vector=state_vector,
            missing_inputs=missing,
            uncertainty_analysis={
                "confidence_level": ConfidenceLevel.INSUFFICIENT_DATA.value,
                "reason": f"Missing mandatory profile/anthropometric inputs: {', '.join(missing)}.",
            },
            limitations=[
                "Sex-specific fat-mass and fat-free-mass reference bands require height, weight, and biological sex."
            ],
        )

    assert height_cm is not None and weight_kg is not None and est_fm is not None and est_ffm is not None
    h_m = height_cm / 100.0
    h2 = h_m ** 2

    state_vector["FM_kg"] = round(est_fm, 2)
    state_vector["FFM_kg"] = round(est_ffm, 2)

    current_fmi = est_fm / h2
    current_ffmi = est_ffm / h2

    # Reference physiological FMI & FFMI bounds (Schutz et al. 2002, Kelly et al. 2009, GLIM 2019)
    if sex == "male":
        fmi_low, fmi_mid, fmi_high = 3.2, 4.8, 6.0
        ffmi_floor = 17.0  # GLIM low FFMI cut-off
        wc_upper_who = 94.0
        bf_low, bf_high = 12.0, 21.0
    else:
        fmi_low, fmi_mid, fmi_high = 5.2, 7.2, 9.0
        ffmi_floor = 15.0  # GLIM low FFMI cut-off
        wc_upper_who = 80.0
        bf_low, bf_high = 21.0, 32.0

    # Waist target range constrained by WHtR 0.42–0.49 AND WHO Europid risk threshold
    wc_target_low = round(0.42 * height_cm, 1)
    wc_target_high = round(min(0.49 * height_cm, wc_upper_who - 1.0), 1)
    if wc_target_high < wc_target_low:
        wc_target_low = round(wc_target_high - 6.0, 1)

    # Medical lean-mass preservation constraint:
    # Target FFM must be >= max(GLIM floor * h^2, 95% of current FFM when current FFM is healthy)
    ffm_glim_min = ffmi_floor * h2
    if current_ffmi < ffmi_floor:
        # Lean mass is already low: DO NOT reduce FFM; prioritize lean mass gain/restoration
        ffm_target_low = round(est_ffm, 1)
        ffm_target_high = round(max(ffm_glim_min, est_ffm * 1.05), 1)
        lean_objective_en = (
            f"Current FFMI ({current_ffmi:.1f} kg/m²) is below the GLIM preservation floor ({ffmi_floor:.1f} kg/m²). "
            "Medical/lean preservation takes precedence: prioritize maintaining or increasing fat-free and skeletal muscle mass."
        )
        lean_objective_fr = (
            f"Le FFMI actuel ({current_ffmi:.1f} kg/m²) est inférieur au seuil de préservation GLIM ({ffmi_floor:.1f} kg/m²). "
            "La préservation ou l'augmentation de la masse maigre est prioritaire."
        )
    else:
        ffm_target_low = round(max(ffm_glim_min, est_ffm * 0.96), 1)
        ffm_target_high = round(est_ffm * 1.02, 1)
        lean_objective_en = (
            f"Preserve fat-free mass within {ffm_target_low:.1f}–{ffm_target_high:.1f} kg "
            f"(>= 96% of current {est_ffm:.1f} kg and above the {ffmi_floor:.1f} kg/m² GLIM floor)."
        )
        lean_objective_fr = (
            f"Préserver la masse non grasse entre {ffm_target_low:.1f} et {ffm_target_high:.1f} kg "
            f"(>= 96 % des {est_ffm:.1f} kg actuels et au-dessus du seuil GLIM de {ffmi_floor:.1f} kg/m²)."
        )

    fm_target_low = round(fmi_low * h2, 1)
    fm_target_high = round(fmi_high * h2, 1)
    fm_target_mid = round(fmi_mid * h2, 1)

    # Check if user is already in favorable adiposity & metabolic state
    already_favorable_adiposity = fmi_low <= current_fmi <= fmi_high and (
        waist_cm is None or waist_cm < wc_upper_who
    )

    # Generate multi-objective candidate grid spanning fat mass & lean preservation trade-offs
    fm_grid = np.linspace(
        min(fm_target_low, est_fm * 0.85),
        max(fm_target_high, min(est_fm, fm_target_high * 1.15)),
        9,
    )
    ffm_grid = np.linspace(ffm_target_low, ffm_target_high, 5)

    candidates: list[dict[str, Any]] = []
    for cand_fm in fm_grid:
        cand_fm_f = float(cand_fm)
        if cand_fm_f <= 2.0:
            continue
        forbes_proj = compute_forbes_projection(
            current_fm_kg=est_fm,
            current_ffm_kg=est_ffm,
            target_fm_kg=cand_fm_f,
        )
        passive_ffm = forbes_proj.get("passive_projected_ffm_kg", est_ffm)
        for cand_ffm in ffm_grid:
            cand_ffm_f = float(cand_ffm)
            cand_wt = cand_fm_f + cand_ffm_f
            cand_bf = (cand_fm_f / cand_wt) * 100.0
            cand_fmi = cand_fm_f / h2
            cand_ffmi = cand_ffm_f / h2
            if cand_ffmi < ffmi_floor - 0.1 and cand_ffm_f < est_ffm:
                continue  # Enforce medical lean-mass floor constraint

            obj_adiposity_dist = abs(cand_fmi - fmi_mid)
            obj_lean_loss = max(0.0, est_ffm - cand_ffm_f)
            obj_feasibility_gap = abs(cand_ffm_f - passive_ffm)

            candidates.append(
                {
                    "target_weight_kg": round(cand_wt, 1),
                    "target_fat_mass_kg": round(cand_fm_f, 1),
                    "target_ffm_kg": round(cand_ffm_f, 1),
                    "target_body_fat_pct": round(cand_bf, 1),
                    "target_fmi": round(cand_fmi, 2),
                    "target_ffmi": round(cand_ffmi, 2),
                    "delta_weight_kg": round(cand_wt - weight_kg, 1),
                    "delta_fat_mass_kg": round(cand_fm_f - est_fm, 1),
                    "delta_ffm_kg": round(cand_ffm_f - est_ffm, 1),
                    "obj_adiposity_distance": round(obj_adiposity_dist, 3),
                    "obj_lean_loss_kg": round(obj_lean_loss, 2),
                    "obj_feasibility_gap": round(obj_feasibility_gap, 2),
                    "tradeoff_note_en": (
                        "Higher lean-mass preservation; requires deliberate resistance/protein support if reducing fat mass."
                        if cand_ffm_f > passive_ffm + 0.5
                        else "Closer to Forbes passive trajectory; greater expected FFM reduction."
                    ),
                    "tradeoff_note_fr": (
                        "Forte préservation de la masse maigre ; exige un soutien musculaire actif en cas de baisse de masse grasse."
                        if cand_ffm_f > passive_ffm + 0.5
                        else "Proche de la trajectoire passive de Forbes ; baisse plus marquée de la masse maigre."
                    ),
                }
            )

    pareto_points = _compute_pareto_non_dominated(candidates)[:12]

    # Suitable weight interval strictly derived from FM_target + FFM_preservation intervals
    wt_low = round(fm_target_low + ffm_target_low, 1)
    wt_high = round(fm_target_high + ffm_target_high, 1)

    # Propagate measurement uncertainty into weight uncertainty band
    mass_uncertainty_kg = round(weight_kg * (bf_uncertainty_pct / 100.0), 1)

    # Metabolic/cardiovascular context modifiers
    metabolic_flags: list[str] = []
    if hba1c_pct is not None and hba1c_pct >= 5.7:
        metabolic_flags.append("elevated_hba1c")
    if fasting_glucose_mmol is not None and fasting_glucose_mmol >= 5.6:
        metabolic_flags.append("elevated_fasting_glucose")
    if triglycerides_mmol is not None and triglycerides_mmol >= 1.7:
        metabolic_flags.append("elevated_triglycerides")
    if systolic_bp is not None and systolic_bp >= 130:
        metabolic_flags.append("elevated_blood_pressure")

    forbes = compute_forbes_projection(
        current_fm_kg=est_fm,
        current_ffm_kg=est_ffm,
        target_fm_kg=fm_target_mid,
    )

    if already_favorable_adiposity and not metabolic_flags:
        summary_en = (
            f"Current body composition (FMI {current_fmi:.1f} kg/m², FFMI {current_ffmi:.1f} kg/m²) falls within "
            f"documented favorable reference intervals. Priority is maintenance and lean-mass preservation "
            f"(compatible weight band: {wt_low:.1f}–{wt_high:.1f} kg ± {mass_uncertainty_kg:.1f} kg measurement uncertainty)."
        )
        summary_fr = (
            f"La composition corporelle actuelle (FMI {current_fmi:.1f} kg/m², FFMI {current_ffmi:.1f} kg/m²) se situe "
            f"dans les intervalles favorables documentés. L'objectif prioritaire est le maintien et la préservation de la masse maigre "
            f"(plage pondérale compatible : {wt_low:.1f}–{wt_high:.1f} kg ± {mass_uncertainty_kg:.1f} kg d'incertitude)."
        )
    else:
        summary_en = (
            f"Based on your current fat-free mass ({est_ffm:.1f} kg, FFMI {current_ffmi:.1f} kg/m²) and sex-specific FMI/WHtR references, "
            f"a body-composition range preserving lean mass ({ffm_target_low:.1f}–{ffm_target_high:.1f} kg) with favorable adiposity "
            f"(FM {fm_target_low:.1f}–{fm_target_high:.1f} kg) corresponds to an estimated weight interval of "
            f"{wt_low:.1f}–{wt_high:.1f} kg (± {mass_uncertainty_kg:.1f} kg measurement uncertainty). "
            "This is a physiological modeling range, not a clinical prescription."
        )
        summary_fr = (
            f"À partir de votre masse non grasse actuelle ({est_ffm:.1f} kg, FFMI {current_ffmi:.1f} kg/m²) et des références FMI/WHtR, "
            f"une composition préservant la masse maigre ({ffm_target_low:.1f}–{ffm_target_high:.1f} kg) avec une adiposité favorable "
            f"(MG {fm_target_low:.1f}–{fm_target_high:.1f} kg) correspond à un intervalle pondéral estimé de "
            f"{wt_low:.1f}–{wt_high:.1f} kg (± {mass_uncertainty_kg:.1f} kg d'incertitude de mesure). "
            "Il s'agit d'une estimation physiologique et non d'une prescription médicale."
        )

    limitations = [
        "Weight interval is derived from fat-mass and fat-free-mass preservation intervals, NOT from generic BMI cut-offs.",
        f"Body composition inputs originate from '{comp_source}' (estimated ±{bf_uncertainty_pct:.1f}% body-fat uncertainty).",
        "Cross-sectional reference ranges (FMI/FFMI/WHtR) do not prove the individualized causal effect of weight change on metabolic markers.",
        "Discuss any target range with a qualified healthcare professional, particularly if metabolic or cardiovascular abnormalities are present.",
    ]
    if skeletal_muscle_mass_kg is None:
        missing.append("skeletal_muscle_mass (optional; refines muscle-specific preservation tracking)")
    if not metabolic_flags and (hba1c_pct is None or triglycerides_mmol is None):
        missing.append("metabolic_labs (HbA1c, fasting glucose, lipids improve cardiometabolic alignment)")

    return OptimizationOutput(
        status="feasible",
        confidence_level=base_confidence.value,
        summary_message_en=summary_en,
        summary_message_fr=summary_fr,
        current_state_vector=state_vector,
        weight_range={
            "current_weight_kg": round(weight_kg, 1),
            "target_min_kg": wt_low,
            "target_max_kg": wt_high,
            "uncertainty_margin_kg": mass_uncertainty_kg,
            "derived_from": "fat_mass_target_interval + lean_mass_preservation_interval",
        },
        body_composition_targets={
            "fat_mass_kg": {"current": round(est_fm, 1), "target_min": fm_target_low, "target_max": fm_target_high},
            "fat_free_mass_kg": {"current": round(est_ffm, 1), "target_min": ffm_target_low, "target_max": ffm_target_high},
            "body_fat_pct": {
                "current": round((est_fm / weight_kg) * 100.0, 1),
                "target_min": bf_low,
                "target_max": bf_high,
            },
            "fmi_kg_m2": {"current": round(current_fmi, 2), "target_min": fmi_low, "target_max": fmi_high},
            "ffmi_kg_m2": {"current": round(current_ffmi, 2), "preservation_floor": ffmi_floor},
            "waist_cm": {"current": round(waist_cm, 1) if waist_cm else None, "target_min": wc_target_low, "target_max": wc_target_high},
            "lean_preservation_objective_en": lean_objective_en,
            "lean_preservation_objective_fr": lean_objective_fr,
            "active_metabolic_considerations": metabolic_flags,
        },
        pareto_frontier=pareto_points,
        forbes_projection=forbes,
        uncertainty_analysis={
            "confidence_level": base_confidence.value,
            "composition_source": comp_source,
            "estimated_body_fat_uncertainty_pct": bf_uncertainty_pct,
            "estimated_mass_uncertainty_kg": mass_uncertainty_kg,
            "method_caveat": (
                "BIA scales estimate FFM/FM via impedance equations sensitive to hydration; "
                "DXA or MRI significantly reduces absolute composition uncertainty."
                if comp_source not in {"dxa", "mri", "ct"}
                else "High-precision clinical imaging reference provided."
            ),
            "causal_caveat": (
                "Population reference ranges represent observational associations and screening thresholds; "
                "they cannot guarantee a specific individual change in HbA1c, lipids, or blood pressure."
            ),
        },
        missing_inputs=missing,
        limitations=limitations,
    )
