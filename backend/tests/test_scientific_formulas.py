"""Unit & regression tests for every scientific indicator formula, unit conversion, and clinical guard."""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import pytest

from app.core.units import (
    UnitConversionError,
    convert_cholesterol_to_mmol_l,
    convert_glucose_to_mg_dl,
    convert_glucose_to_mmol_l,
    convert_hba1c_to_percent,
    convert_insulin_to_uu_ml,
    convert_length_to_cm,
    convert_mass_to_kg,
    convert_triglycerides_to_mmol_l,
)
from app.references.evaluator import evaluate_indicator_value
from app.scientific.anthropometry.absi import ABSIIndicator
from app.scientific.anthropometry.avi import AVIIndicator
from app.scientific.anthropometry.bai import BAIIndicator
from app.scientific.anthropometry.bmi import BMIIndicator
from app.scientific.anthropometry.bri import BRIIndicator
from app.scientific.anthropometry.conicity import ConicityIndexIndicator
from app.scientific.anthropometry.rfm import RFMIndicator
from app.scientific.anthropometry.whr import WHRIndicator
from app.scientific.anthropometry.whtr import WHtRIndicator
from app.scientific.anthropometry.wwi import WWIIndicator
from app.scientific.base import CalculationContext, ObservationValue
from app.scientific.body_composition.fmi_ffmi import FFMIIndicator, FMIIndicator
from app.scientific.body_composition.smi_almi import (
    ALMIIndicator,
    SMIHeightIndicator,
    SMIPercentIndicator,
)
from app.scientific.cardiovascular.hemodynamics import (
    ApproximateMAPIndicator,
    PulsePressureIndicator,
)
from app.scientific.cardiovascular.risk_models import SCORE2Indicator, SCORE2OPIndicator
from app.scientific.metabolic.glycemic import HOMAIRIndicator, QUICKIIndicator, TyGIndicator
from app.scientific.metabolic.lipids import (
    LDLHDLRatioIndicator,
    NonHDLIndicator,
    TCHDLRatioIndicator,
    TGHDLRatioIndicator,
)
from app.scientific.metabolic.visceral import LAPIndicator, VAIIndicator


def test_unit_conversions_accuracy():
    assert convert_mass_to_kg(220.462262, "lb") == pytest.approx(100.0, rel=1e-4)
    assert convert_length_to_cm(70.0, "in") == pytest.approx(177.8, rel=1e-4)
    assert convert_glucose_to_mmol_l(90.091, "mg/dL") == pytest.approx(5.0, rel=1e-4)
    assert convert_glucose_to_mg_dl(5.0, "mmol/L") == pytest.approx(90.091, rel=1e-4)
    assert convert_insulin_to_uu_ml(69.45, "pmol/L") == pytest.approx(10.0, rel=1e-4)
    assert convert_cholesterol_to_mmol_l(193.35, "mg/dL") == pytest.approx(5.0, rel=1e-4)
    assert convert_triglycerides_to_mmol_l(150.0, "mg/dL") == pytest.approx(1.6936, rel=1e-3)
    # IFCC 42 mmol/mol -> NGSP 6.0% (Hoelzel master equation: 0.09148*42 + 2.152 = 5.994)
    assert convert_hba1c_to_percent(42.0, "mmol/mol") == pytest.approx(5.994, rel=1e-3)

    with pytest.raises(UnitConversionError):
        convert_mass_to_kg(75.0, "stone_unsupported")
    with pytest.raises(UnitConversionError):
        convert_glucose_to_mmol_l(5.0, "invalid_unit")


def test_anthropometric_formulas_verified_values():
    """Verify BMI, WHtR, WHR, ABSI, BRI, BAI, RFM, Conicity Index, AVI, WWI against exact analytical values."""
    now = datetime.now(timezone.utc)
    ctx = CalculationContext(
        age_years=42.0,
        biological_sex="male",
        observations={
            "weight": ObservationValue(80.0, "kg", now),
            "height": ObservationValue(180.0, "cm", now),
            "waist_circumference": ObservationValue(92.0, "cm", now),
            "hip_circumference": ObservationValue(100.0, "cm", now),
        },
    )

    # BMI = 80 / 1.8^2 = 24.691358 -> 24.69
    bmi = BMIIndicator().calculate(ctx)
    assert bmi.calculable and bmi.value == pytest.approx(24.69, abs=0.01)

    # WHtR = 92 / 180 = 0.5111
    whtr = WHtRIndicator().calculate(ctx)
    assert whtr.calculable and whtr.value == pytest.approx(0.5111, abs=0.001)

    # WHR = 92 / 100 = 0.92
    whr = WHRIndicator().calculate(ctx)
    assert whr.calculable and whr.value == pytest.approx(0.92, abs=0.001)

    # ABSI = 0.92 / ((24.691358^(2/3)) * sqrt(1.8)) = 0.08088
    expected_absi = 0.92 / (((80.0 / 3.24) ** (2 / 3)) * math.sqrt(1.8))
    absi = ABSIIndicator().calculate(ctx)
    assert absi.calculable and absi.value == pytest.approx(expected_absi, abs=1e-4)

    # BRI = 364.2 - 365.5 * sqrt(1 - (0.92 / (pi * 1.8))^2)
    expected_bri = 364.2 - 365.5 * math.sqrt(1.0 - (0.92 / (math.pi * 1.8)) ** 2)
    bri = BRIIndicator().calculate(ctx)
    assert bri.calculable and bri.value == pytest.approx(expected_bri, abs=0.02)

    # BAI = 100 / 1.8^1.5 - 18 = 23.408
    bai = BAIIndicator().calculate(ctx)
    assert bai.calculable and bai.value == pytest.approx(100.0 / (1.8 ** 1.5) - 18.0, abs=0.02)

    # RFM (male) = 64 - 20 * (1.8 / 0.92) = 24.87%
    rfm_m = RFMIndicator().calculate(ctx)
    assert rfm_m.calculable and rfm_m.value == pytest.approx(64.0 - 20.0 * (1.8 / 0.92), abs=0.02)

    # RFM (female) = 76 - 20 * (1.8 / 0.92) = 36.87%
    ctx.biological_sex = "female"
    rfm_f = RFMIndicator().calculate(ctx)
    assert rfm_f.calculable and rfm_f.value == pytest.approx(76.0 - 20.0 * (1.8 / 0.92), abs=0.02)

    # RFM refuses unsupported sex
    ctx.biological_sex = "not_provided"
    rfm_np = RFMIndicator().calculate(ctx)
    assert not rfm_np.calculable

    # Conicity Index = 0.92 / (0.109 * sqrt(80 / 1.8))
    ci = ConicityIndexIndicator().calculate(ctx)
    assert ci.calculable and ci.value == pytest.approx(0.92 / (0.109 * math.sqrt(80.0 / 1.8)), abs=0.001)

    # AVI = (2 * 92^2 + 0.7 * (92 - 100)^2) / 1000 = 16.9728 L
    avi = AVIIndicator().calculate(ctx)
    assert avi.calculable and avi.value == pytest.approx(16.97, abs=0.02)

    # WWI = 92 / sqrt(80) = 10.2859
    wwi = WWIIndicator().calculate(ctx)
    assert wwi.calculable and wwi.value == pytest.approx(92.0 / math.sqrt(80.0), abs=0.02)


def test_bri_out_of_domain_guard():
    ctx = CalculationContext(
        observations={
            "waist_circumference": ObservationValue(600.0, "cm"),
            "height": ObservationValue(150.0, "cm"),
        }
    )
    res = BRIIndicator().calculate(ctx)
    assert not res.calculable
    assert any("domain" in w.lower() for w in res.warnings)


def test_body_composition_indicators_and_date_compatibility():
    now = datetime.now(timezone.utc)
    ctx = CalculationContext(
        biological_sex="male",
        observations={
            "height": ObservationValue(180.0, "cm", now),
            "weight": ObservationValue(80.0, "kg", now),
            "body_fat_percentage": ObservationValue(20.0, "%", now, method="renpho_morphoscan_base"),
            "skeletal_muscle_mass": ObservationValue(35.0, "kg", now, method="renpho_morphoscan_base"),
            "appendicular_lean_mass": ObservationValue(26.0, "kg", now, method="dxa"),
        },
    )
    # FM = 16 kg -> FMI = 16 / 3.24 = 4.94; FFM = 64 kg -> FFMI = 64 / 3.24 = 19.75
    fmi = FMIIndicator().calculate(ctx)
    ffmi = FFMIIndicator().calculate(ctx)
    assert fmi.calculable and fmi.value == pytest.approx(4.94, abs=0.02)
    assert ffmi.calculable and ffmi.value == pytest.approx(19.75, abs=0.02)
    assert any("estimate" in w.lower() for w in fmi.warnings)

    # Incompatible dates (> 14 days apart) refuse derivation
    ctx_old = CalculationContext(
        observations={
            "height": ObservationValue(180.0, "cm", now),
            "weight": ObservationValue(80.0, "kg", now - timedelta(days=30)),
            "body_fat_percentage": ObservationValue(20.0, "%", now, method="bia_other"),
        }
    )
    assert not FMIIndicator().calculate(ctx_old).calculable

    # Distinct muscle indices
    smi_h = SMIHeightIndicator().calculate(ctx)
    smi_p = SMIPercentIndicator().calculate(ctx)
    almi = ALMIIndicator().calculate(ctx)
    assert smi_h.value == pytest.approx(35.0 / 3.24, abs=0.02)
    assert smi_p.value == pytest.approx(43.75, abs=0.02)
    assert almi.value == pytest.approx(26.0 / 3.24, abs=0.02)
    assert almi.confidence == "HIGH_CONFIDENCE"  # DXA method


def test_visceral_and_glycemic_surrogates_fasting_and_domain_guards():
    now = datetime.now(timezone.utc)
    ctx = CalculationContext(
        biological_sex="male",
        observations={
            "weight": ObservationValue(85.0, "kg", now),
            "height": ObservationValue(178.0, "cm", now),
            "waist_circumference": ObservationValue(98.0, "cm", now),
            "triglycerides": ObservationValue(1.8, "mmol/L", now, fasting_status="yes"),
            "hdl_cholesterol": ObservationValue(1.1, "mmol/L", now, fasting_status="yes"),
            "total_cholesterol": ObservationValue(5.4, "mmol/L", now, fasting_status="yes"),
            "ldl_cholesterol": ObservationValue(3.5, "mmol/L", now, fasting_status="yes"),
            "fasting_glucose": ObservationValue(5.5, "mmol/L", now, fasting_status="yes"),
            "fasting_insulin": ObservationValue(10.0, "µU/mL", now, fasting_status="yes"),
        },
    )

    # Male LAP = (98 - 65) * 1.8 = 59.4
    lap = LAPIndicator().calculate(ctx)
    assert lap.calculable and lap.value == pytest.approx(59.4, abs=0.05)

    # Male LAP domain violation: WC <= 65 cm must refuse
    ctx_small = CalculationContext(
        biological_sex="male",
        observations={
            "waist_circumference": ObservationValue(64.0, "cm", now),
            "triglycerides": ObservationValue(1.2, "mmol/L", now, fasting_status="yes"),
        },
    )
    assert not LAPIndicator().calculate(ctx_small).calculable

    # VAI male
    bmi = 85.0 / (1.78 ** 2)
    expected_vai = (98.0 / (39.68 + 1.88 * bmi)) * (1.8 / 1.03) * (1.31 / 1.1)
    vai = VAIIndicator().calculate(ctx)
    assert vai.calculable and vai.value == pytest.approx(expected_vai, abs=0.02)

    # HOMA-IR = (5.5 * 10.0) / 22.5 = 2.444 -> 2.44
    homa = HOMAIRIndicator().calculate(ctx)
    assert homa.calculable and homa.value == pytest.approx(2.44, abs=0.02)

    # QUICKI = 1 / (log10(10) + log10(5.5 * 18.0182))
    expected_quicki = 1.0 / (math.log10(10.0) + math.log10(5.5 * 18.0182))
    quicki = QUICKIIndicator().calculate(ctx)
    assert quicki.calculable and quicki.value == pytest.approx(expected_quicki, abs=0.001)

    # TyG = ln((1.8*88.57 * 5.5*18.0182) / 2)
    expected_tyg = math.log((1.8 * 88.57 * 5.5 * 18.0182) / 2.0)
    tyg = TyGIndicator().calculate(ctx)
    assert tyg.calculable and tyg.value == pytest.approx(expected_tyg, abs=0.01)

    # Non-fasting glucose MUST block HOMA-IR, QUICKI, TyG
    ctx.observations["fasting_glucose"].fasting_status = "no"
    assert not HOMAIRIndicator().calculate(ctx).calculable
    assert not QUICKIIndicator().calculate(ctx).calculable
    assert not TyGIndicator().calculate(ctx).calculable

    # Lipids
    assert NonHDLIndicator().calculate(ctx).value == pytest.approx(4.3, abs=0.01)
    assert TGHDLRatioIndicator().calculate(ctx).value == pytest.approx(1.8 / 1.1, abs=0.02)
    assert TCHDLRatioIndicator().calculate(ctx).value == pytest.approx(5.4 / 1.1, abs=0.02)
    assert LDLHDLRatioIndicator().calculate(ctx).value == pytest.approx(3.5 / 1.1, abs=0.02)


def test_hemodynamics_and_score2_applicability():
    now = datetime.now(timezone.utc)
    ctx = CalculationContext(
        age_years=55.0,
        biological_sex="male",
        smoking_status="never",
        european_risk_region="low",
        diabetes_status="no",
        prior_cvd_status="no",
        observations={
            "systolic_bp": ObservationValue(130.0, "mmHg", now),
            "diastolic_bp": ObservationValue(80.0, "mmHg", now),
            "total_cholesterol": ObservationValue(5.5, "mmol/L", now),
            "hdl_cholesterol": ObservationValue(1.3, "mmol/L", now),
        },
    )
    pp = PulsePressureIndicator().calculate(ctx)
    map_est = ApproximateMAPIndicator().calculate(ctx)
    assert pp.value == 50.0
    assert map_est.value == pytest.approx(96.7, abs=0.1)
    assert any("estimate" in w.lower() for w in map_est.warnings)

    # SCORE2 valid for 55y European male without CVD/diabetes (typically ~3–5% in low-risk region)
    s2 = SCORE2Indicator().calculate(ctx)
    assert s2.calculable
    assert 1.0 < s2.value < 15.0

    # SCORE2-OP must refuse age 55
    assert not SCORE2OPIndicator().calculate(ctx).calculable

    # SCORE2 must refuse diabetes == yes
    ctx.diabetes_status = "yes"
    assert not SCORE2Indicator().calculate(ctx).calculable

    # SCORE2 must refuse age < 40
    ctx.diabetes_status = "no"
    ctx.age_years = 34.0
    assert not SCORE2Indicator().calculate(ctx).calculable

    # SCORE2-OP works for age 75
    ctx.age_years = 75.0
    s2op = SCORE2OPIndicator().calculate(ctx)
    assert s2op.calculable and 5.0 < s2op.value < 60.0


def test_reference_evaluator_refuses_invented_thresholds():
    # BAI has no universal clinical threshold -> must return UNKNOWN with explicit evidence notice
    ev = evaluate_indicator_value("bai", 24.5, sex="male")
    assert not ev.has_validated_threshold
    assert ev.status.value == "UNKNOWN"
    assert "Insufficient evidence" in ev.label_en

    # WHtR has validated NICE/Ashwell threshold
    ev_whtr = evaluate_indicator_value("whtr", 0.54, sex="male")
    assert ev_whtr.has_validated_threshold
    assert ev_whtr.status.value == "ABNORMAL"
