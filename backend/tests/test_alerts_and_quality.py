"""Tests for FSM alert transitions, combined non-double-counting rules, urgent criteria, and Data Quality Engine."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.alerts.combined_rules import evaluate_combined_rules
from app.alerts.state_machine import AlertSignal, apply_alert_signal, manually_resolve_alert
from app.alerts.urgent_rules import evaluate_urgent_criteria
from app.analytics.data_quality import run_data_quality_audit
from app.core.constants import AlertState
from app.models.alerts import AlertTransition
from app.models.user import User


def test_urgent_criteria_trigger_on_single_variable():
    findings = evaluate_urgent_criteria({"systolic_bp_mmhg": 185.0, "diastolic_bp_mmhg": 100.0})
    assert len(findings) == 1
    assert findings[0].rule_id == "URG_BP_CRISIS"

    findings_tg = evaluate_urgent_criteria({"triglycerides_mmol_l": 11.2})
    assert any(f.rule_id == "URG_SEVERE_HYPERTRIGLYCERIDEMIA" for f in findings_tg)

    findings_glu = evaluate_urgent_criteria({"fasting_glucose_mmol_l": 2.6})
    assert any(f.rule_id == "URG_LEVEL2_HYPOGLYCEMIA" for f in findings_glu)


def test_combined_rules_do_not_double_count_correlated_adiposity():
    """BMI, WHtR, BRI, and WC are correlated central-adiposity measures and MUST count as only ONE domain."""
    findings = evaluate_combined_rules(
        normalized_inputs={
            "waist_cm": 105.0,
            "triglycerides_mmol_l": 1.1,
            "triglycerides_fasting": "yes",
            "hdl_mmol_l": 1.4,
            "systolic_bp_mmhg": 116.0,
            "diastolic_bp_mmhg": 72.0,
            "hba1c_pct": 5.2,
        },
        indicator_values={"bmi": 31.0, "whtr": 0.58, "bri": 5.8},
        sex="male",
    )
    # Only central adiposity is unfavorable -> must NOT trigger >=3 domain cluster
    assert not any(f.rule.rule_id == "COMB_CARDIOMETABOLIC_CLUSTER" for f in findings)

    # Now add 2 more distinct domains (TG >= 1.7 + BP >= 130) -> 3 independent domains
    findings_cluster = evaluate_combined_rules(
        normalized_inputs={
            "waist_cm": 105.0,
            "triglycerides_mmol_l": 2.2,
            "triglycerides_fasting": "yes",
            "hdl_mmol_l": 1.4,
            "systolic_bp_mmhg": 138.0,
            "diastolic_bp_mmhg": 88.0,
            "hba1c_pct": 5.2,
        },
        indicator_values={"bmi": 31.0, "whtr": 0.58},
        sex="male",
    )
    rule_ids = {f.rule.rule_id for f in findings_cluster}
    assert "COMB_CARDIOMETABOLIC_CLUSTER" in rule_ids
    assert "COMB_HYPERTRIGLYCERIDEMIC_WAIST" in rule_ids


def test_fsm_alert_transitions_and_missing_data_preservation(db_session):
    user = User(email="fsm_test@example.com", hashed_password="x")
    db_session.add(user)
    db_session.commit()

    def make_sig(state: AlertState, sev: str, val: float):
        return AlertSignal(
            rule_id="IND_WHTR",
            alert_key="ind:whtr_test",
            alert_type="individual",
            target_state=state,
            severity=sev,
            title_en="WHtR Alert",
            title_fr="Alerte WHtR",
            message_en="Msg",
            message_fr="Msg",
            explanation_en="Exp",
            explanation_fr="Exp",
            triggered_variables={"whtr": val},
            thresholds_used={"upper": 0.50},
            scientific_reference="Ashwell 2012",
        )

    # UNKNOWN -> WATCH
    al = apply_alert_signal(db_session, user.id, make_sig(AlertState.WATCH, "WATCH", 0.50))
    db_session.commit()
    assert al is not None and al.state == "WATCH" and al.is_active

    # Missing data (UNKNOWN) MUST NOT clear active alert!
    al_same = apply_alert_signal(db_session, user.id, make_sig(AlertState.UNKNOWN, "UNKNOWN", 0.0))
    db_session.commit()
    assert al_same.state == "WATCH" and al_same.is_active

    # WATCH -> ABNORMAL
    al = apply_alert_signal(db_session, user.id, make_sig(AlertState.ABNORMAL, "ABNORMAL", 0.56))
    db_session.commit()
    assert al.state == "ABNORMAL" and al.confirmation_count == 2

    # ABNORMAL -> RESOLVED when favorable measurement returns
    al = apply_alert_signal(db_session, user.id, make_sig(AlertState.NORMAL, "FAVORABLE", 0.46))
    db_session.commit()
    assert al.state == "RESOLVED" and not al.is_active

    transitions = db_session.query(AlertTransition).filter(AlertTransition.alert_id == al.id).all()
    assert len(transitions) == 3  # UNKNOWN->WATCH, WATCH->ABNORMAL, ABNORMAL->RESOLVED

    # Manual resolve works cleanly after reactivation
    al = apply_alert_signal(db_session, user.id, make_sig(AlertState.CRITICAL, "URGENT", 0.65))
    db_session.commit()
    assert al.state == "CRITICAL"
    manually_resolve_alert(db_session, al, "Reviewed with physician")
    db_session.commit()
    assert al.state == "RESOLVED"


def test_data_quality_engine_detects_contradictions_staleness_and_fasting():
    now = datetime.now(timezone.utc)
    report = run_data_quality_audit(
        profile={"height_cm": 175.0, "biological_sex": "male"},
        measurements=[
            {"measurement_type": "systolic_bp", "value": 80.0, "unit": "mmHg", "measured_at": now},
            {"measurement_type": "diastolic_bp", "value": 120.0, "unit": "mmHg", "measured_at": now},
            {"measurement_type": "weight", "value": 78.0, "unit": "kg", "measured_at": now - timedelta(days=200)},
        ],
        body_comp_records=[
            {"measured_at": now - timedelta(days=30), "method_type": "renpho_morphoscan_base", "total_body_mass_kg": 78.0, "fat_mass_kg": 18.0, "fat_free_mass_kg": 60.0},
            {"measured_at": now, "method_type": "dxa", "total_body_mass_kg": 78.0, "fat_mass_kg": 16.0, "fat_free_mass_kg": 62.0},
        ],
        lab_results=[
            {"marker_code": "fasting_glucose", "value": 6.1, "unit": "mmol/L", "collected_at": now, "fasting_status": "no"},
            {"marker_code": "total_cholesterol", "value": 4.0, "unit": "mmol/L", "collected_at": now, "fasting_status": "yes"},
            {"marker_code": "hdl_cholesterol", "value": 5.0, "unit": "mmol/L", "collected_at": now, "fasting_status": "yes"},
        ],
        now=now,
    )
    codes = {i.code for i in report.issues}
    assert "CONTRADICTORY_BP" in codes
    assert "OUTDATED_MEASUREMENT" in codes
    assert "INCOMPATIBLE_BODY_COMP_DEVICES" in codes
    assert "NON_FASTING_LAB" in codes
    assert "CONTRADICTORY_LIPIDS" in codes
    assert report.overall_confidence == "LOW_CONFIDENCE"
