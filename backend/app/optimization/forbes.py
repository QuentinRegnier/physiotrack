"""Forbes (1987) Body-Composition Companion Model.

Original publication:
Forbes GB. Lean body mass-body fat interrelationships in humans.
Nutr Rev. 1987;45(8):225-231. DOI: 10.1111/j.1753-4887.1987.tb02684.x
(Also Hall KD, Br J Nutr. 2007;97(6):1059-1063 for mathematical integration during weight change.)

Equation:
- Cross-sectional / companion curve: FFM = C * ln(FM) + D  (with population constant C ≈ 10.4 kg)
- Differential partitioning ratio:   dFFM / dFM = C / FM   =>  dFFM / dBW = C / (C + FM)
- Integrated weight-change curve:    FFM_new = FFM_0 + C * ln(FM_new / FM_0)

Important clinical caveat:
This is a population-derived model reflecting passive energy restriction/surplus without
targeted lean-mass preservation stimuli. It is NEVER a personalized guarantee.
"""

from __future__ import annotations

import math
from typing import Any

FORBES_CONSTANT_C_KG = 10.4  # Classic Forbes (1987) population parameter (kg)


def compute_forbes_projection(
    *,
    current_fm_kg: float,
    current_ffm_kg: float,
    target_fm_kg: float,
) -> dict[str, Any]:
    """Compute passive Forbes trajectory from current (FM, FFM) to target FM."""
    if current_fm_kg <= 0 or current_ffm_kg <= 0 or target_fm_kg <= 0:
        return {
            "applicable": False,
            "reason": "Current fat mass, fat-free mass, and target fat mass must be strictly positive.",
        }

    # Instantaneous fraction of weight change predicted to come from FFM at baseline FM
    instantaneous_ffm_fraction = FORBES_CONSTANT_C_KG / (FORBES_CONSTANT_C_KG + current_fm_kg)

    # Integrated Forbes trajectory: ΔFFM = C * ln(FM_target / FM_current)
    delta_fm = target_fm_kg - current_fm_kg
    delta_ffm_passive = FORBES_CONSTANT_C_KG * math.log(target_fm_kg / current_fm_kg)
    projected_ffm_passive = max(0.0, current_ffm_kg + delta_ffm_passive)
    projected_weight_passive = target_fm_kg + projected_ffm_passive

    return {
        "applicable": True,
        "model_name": "Forbes (1987) Companion Lean-Fat Equation",
        "equation": "ΔFFM = C × ln(FM_target / FM_current), C = 10.4 kg; dFFM/dBW = C / (C + FM)",
        "constant_c_kg": FORBES_CONSTANT_C_KG,
        "baseline_fm_kg": round(current_fm_kg, 2),
        "baseline_ffm_kg": round(current_ffm_kg, 2),
        "target_fm_kg": round(target_fm_kg, 2),
        "delta_fm_kg": round(delta_fm, 2),
        "instantaneous_ffm_share_pct": round(instantaneous_ffm_fraction * 100.0, 1),
        "passive_predicted_delta_ffm_kg": round(delta_ffm_passive, 2),
        "passive_projected_ffm_kg": round(projected_ffm_passive, 2),
        "passive_projected_weight_kg": round(projected_weight_passive, 2),
        "reference": "Forbes GB. Nutr Rev. 1987;45(8):225-231. DOI: 10.1111/j.1753-4887.1987.tb02684.x; Hall KD. Br J Nutr. 2007;97:1059-1063.",
        "population": "Derived primarily from adult human cross-sectional and longitudinal dietary weight-change studies (originally predominantly female cohorts).",
        "limitations": (
            "Population-average mathematical curve — NOT an individual guarantee. "
            "Assumes passive energy imbalance; resistance exercise, protein adequacy, age, hormonal status, "
            "and rate of weight change substantially shift real-world ΔFFM/ΔBW away from the Forbes curve."
        ),
    }
