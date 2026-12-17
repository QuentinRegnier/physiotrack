"""Tests for Forbes (1987) model, multi-objective Pareto optimization, lean preservation, and longitudinal analytics."""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import pytest

from app.analytics.longitudinal import build_longitudinal_series, compute_body_composition_deltas
from app.optimization.engine import run_target_optimization
from app.optimization.forbes import FORBES_CONSTANT_C_KG, compute_forbes_projection


def test_forbes_equation_exact_math():
    proj = compute_forbes_projection(current_fm_kg=25.0, current_ffm_kg=60.0, target_fm_kg=15.0)
    assert proj["applicable"]
    expected_delta_ffm = FORBES_CONSTANT_C_KG * math.log(15.0 / 25.0)
    assert proj["passive_predicted_delta_ffm_kg"] == pytest.approx(expected_delta_ffm, abs=0.02)
    expected_share = FORBES_CONSTANT_C_KG / (FORBES_CONSTANT_C_KG + 25.0) * 100.0
    assert proj["instantaneous_ffm_share_pct"] == pytest.approx(expected_share, abs=0.1)


def test_optimization_refuses_when_insufficient_data():
    out = run_target_optimization(
        sex="not_provided",
        age_years=35.0,
        height_cm=180.0,
        weight_kg=85.0,
        waist_cm=None,
        fat_mass_kg=None,
        fat_free_mass_kg=None,
        body_fat_pct=None,
        skeletal_muscle_mass_kg=None,
        visceral_adipose_estimate=None,
        body_comp_method=None,
        rfm_pct=None,
        systolic_bp=None,
        diastolic_bp=None,
        fasting_glucose_mmol=None,
        hba1c_pct=None,
        non_hdl_mmol=None,
        triglycerides_mmol=None,
        hdl_mmol=None,
    )
    assert out.status == "insufficient_data"
    assert "Insufficient data" in out.summary_message_en
    assert out.weight_range is None


def test_optimization_preserves_lean_mass_and_produces_pareto_frontier():
    # Muscular male: 180 cm, 92 kg, FFM 70 kg (FFMI 21.6), FM 22 kg (FMI 6.79)
    # Generic BMI < 25 would wrongly say < 81 kg (forcing massive muscle loss!).
    # PhysioTrack must anchor around preserving FFM ~67.2-71.4 kg + FM ~10.4-19.4 kg -> ~77.6-90.8 kg.
    out = run_target_optimization(
        sex="male",
        age_years=38.0,
        height_cm=180.0,
        weight_kg=92.0,
        waist_cm=94.0,
        fat_mass_kg=22.0,
        fat_free_mass_kg=70.0,
        body_fat_pct=23.9,
        skeletal_muscle_mass_kg=39.0,
        visceral_adipose_estimate=9.0,
        body_comp_method="dxa",
        rfm_pct=25.7,
        systolic_bp=122.0,
        diastolic_bp=78.0,
        fasting_glucose_mmol=5.2,
        hba1c_pct=5.4,
        non_hdl_mmol=3.2,
        triglycerides_mmol=1.3,
        hdl_mmol=1.3,
    )
    assert out.status == "feasible"
    assert out.confidence_level == "HIGH_CONFIDENCE"
    assert out.weight_range is not None
    assert out.weight_range["target_max_kg"] > 81.0  # Respects high FFM rather than naive BMI=25 cap!
    assert len(out.pareto_frontier) >= 2
    assert out.body_composition_targets["fat_free_mass_kg"]["target_min"] >= 67.0
    assert out.forbes_projection is not None and out.forbes_projection["applicable"]


def test_longitudinal_series_and_body_composition_deltas():
    t0 = datetime(2026, 1, 10, 8, 0, tzinfo=timezone.utc)
    records = [
        {"observed_at": t0 + timedelta(days=i * 7), "value": 85.0 - i * 0.4, "unit": "kg", "source_category": "PERSONAL"}
        for i in range(6)
    ]
    res = build_longitudinal_series(records, granularity="weekly", smoothing_window=3)
    assert res["count"] == 6
    assert res["summary"]["delta"] == pytest.approx(-2.0, abs=0.05)
    assert res["summary"]["observational_slope_per_30_days"] < 0

    bc_deltas = compute_body_composition_deltas(
        [
            {"measured_at": t0, "method_type": "renpho_morphoscan_base", "total_body_mass_kg": 85.0, "fat_mass_kg": 22.0, "fat_free_mass_kg": 63.0},
            {"measured_at": t0 + timedelta(days=60), "method_type": "renpho_morphoscan_base", "total_body_mass_kg": 82.0, "fat_mass_kg": 19.2, "fat_free_mass_kg": 62.8},
        ]
    )
    assert bc_deltas["comparable"] is True
    assert bc_deltas["deltas"]["fat_mass_kg"]["delta"] == pytest.approx(-2.8, abs=0.01)
    assert bc_deltas["deltas"]["fat_free_mass_kg"]["delta"] == pytest.approx(-0.2, abs=0.01)
