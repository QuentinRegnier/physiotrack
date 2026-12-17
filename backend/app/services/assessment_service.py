"""Orchestration service connecting observations -> scientific engine -> references -> FSM alerts -> optimization."""

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.alerts.combined_rules import evaluate_combined_rules
from app.alerts.state_machine import (
    AlertSignal,
    apply_alert_signal,
    map_universal_status_to_alert_state,
)
from app.alerts.urgent_rules import evaluate_urgent_criteria
from app.analytics.data_quality import run_data_quality_audit
from app.core.constants import AlertState, UniversalStatus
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
from app.models.labs import LaboratoryResult
from app.models.measurements import BodyCompositionMeasurement, Measurement
from app.models.scientific import IndicatorResult
from app.models.system import Assessment, OptimizationResult
from app.models.user import UserProfile
from app.optimization.engine import run_target_optimization
from app.references.evaluator import evaluate_indicator_value, serialize_threshold_bands
from app.scientific.base import CalculationContext, ObservationValue
from app.scientific.registry import calculate_all_indicators

STATUS_PRIORITY = {
    UniversalStatus.UNKNOWN.value: 0,
    UniversalStatus.FAVORABLE.value: 1,
    UniversalStatus.WATCH.value: 2,
    UniversalStatus.ABNORMAL.value: 3,
    UniversalStatus.CONCERNING.value: 4,
    UniversalStatus.URGENT.value: 5,
}


def _compute_age_years(dob: date | None) -> float | None:
    if dob is None:
        return None
    today = date.today()
    days = (today - dob).days
    return round(days / 365.2425, 2)


def build_user_calculation_context(
    db: Session, user_id: str
) -> tuple[CalculationContext, dict[str, Any], dict[str, Any]]:
    """Build CalculationContext + normalized flat dictionary + raw audit inputs from latest user records."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    measurements = (
        db.query(Measurement)
        .filter(Measurement.user_id == user_id, Measurement.is_deleted.is_(False))
        .order_by(Measurement.measured_at.asc())
        .all()
    )
    body_comps = (
        db.query(BodyCompositionMeasurement)
        .filter(BodyCompositionMeasurement.user_id == user_id, BodyCompositionMeasurement.is_deleted.is_(False))
        .order_by(BodyCompositionMeasurement.measured_at.asc())
        .all()
    )
    labs = (
        db.query(LaboratoryResult)
        .filter(LaboratoryResult.user_id == user_id, LaboratoryResult.is_deleted.is_(False))
        .order_by(LaboratoryResult.collected_at.asc())
        .all()
    )

    age_years = _compute_age_years(profile.date_of_birth) if profile else None
    ctx = CalculationContext(
        age_years=age_years,
        biological_sex=profile.biological_sex if profile else "not_provided",
        smoking_status=profile.smoking_status if profile else "not_provided",
        european_risk_region=profile.european_risk_region if profile else "not_provided",
        diabetes_status=profile.diabetes_status if profile else "not_provided",
        prior_cvd_status=profile.prior_cvd_status if profile else "not_provided",
        country_code=profile.country_code if profile else None,
    )

    if profile and profile.height_cm is not None:
        ctx.observations["height"] = ObservationValue(
            value=profile.height_cm,
            unit="cm",
            observed_at=profile.updated_at,
            source_category="PERSONAL",
            method="profile",
        )

    for m in measurements:
        ctx.observations[m.measurement_type] = ObservationValue(
            value=m.value,
            unit=m.unit,
            observed_at=m.measured_at,
            source_category=m.source_category,
            method=m.measurement_method,
            origin_kind=m.origin_kind,
        )

    latest_bc = body_comps[-1] if body_comps else None
    if latest_bc is not None:
        if latest_bc.total_body_mass_kg is not None:
            ctx.observations["body_comp_weight"] = ObservationValue(
                value=latest_bc.total_body_mass_kg,
                unit="kg",
                observed_at=latest_bc.measured_at,
                source_category=latest_bc.source_category,
                method=latest_bc.method_type,
                origin_kind=latest_bc.origin_kind,
            )
            if "weight" not in ctx.observations:
                ctx.observations["weight"] = ctx.observations["body_comp_weight"]
        for attr, key, unit in [
            ("body_fat_percentage", "body_fat_percentage", "%"),
            ("fat_mass_kg", "fat_mass", "kg"),
            ("fat_free_mass_kg", "fat_free_mass", "kg"),
            ("lean_mass_kg", "lean_mass", "kg"),
            ("skeletal_muscle_mass_kg", "skeletal_muscle_mass", "kg"),
            ("appendicular_lean_mass_kg", "appendicular_lean_mass", "kg"),
            ("visceral_adipose_estimate", "visceral_adipose_estimate", latest_bc.visceral_adipose_unit or "index"),
        ]:
            val = getattr(latest_bc, attr)
            if val is not None:
                ctx.observations[key] = ObservationValue(
                    value=val,
                    unit=unit,
                    observed_at=latest_bc.measured_at,
                    source_category=latest_bc.source_category,
                    method=latest_bc.method_type,
                    origin_kind=latest_bc.origin_kind,
                )

    for lab in labs:
        ctx.observations[lab.marker_code] = ObservationValue(
            value=lab.value,
            unit=lab.unit,
            observed_at=lab.collected_at,
            source_category=lab.source_category,
            method=lab.methodology,
            fasting_status=lab.fasting_status,
            origin_kind="clinically_measured",
        )

    # Normalized scalar lookup for rules & optimization
    norm: dict[str, Any] = {}
    try:
        if (o := ctx.get_obs("height")) is not None:
            norm["height_cm"] = convert_length_to_cm(o.value, o.unit)
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("weight")) is not None:
            norm["weight_kg"] = convert_mass_to_kg(o.value, o.unit)
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("waist_circumference")) is not None:
            norm["waist_cm"] = convert_length_to_cm(o.value, o.unit)
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("systolic_bp")) is not None:
            norm["systolic_bp_mmhg"] = convert_bp_to_mmhg(o.value, o.unit)
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("diastolic_bp")) is not None:
            norm["diastolic_bp_mmhg"] = convert_bp_to_mmhg(o.value, o.unit)
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("fasting_glucose")) is not None:
            norm["fasting_glucose_mmol_l"] = convert_glucose_to_mmol_l(o.value, o.unit)
            norm["fasting_glucose_fasting"] = o.fasting_status
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("hba1c")) is not None:
            norm["hba1c_pct"] = convert_hba1c_to_percent(o.value, o.unit)
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("triglycerides")) is not None:
            norm["triglycerides_mmol_l"] = convert_triglycerides_to_mmol_l(o.value, o.unit)
            norm["triglycerides_fasting"] = o.fasting_status
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("hdl_cholesterol")) is not None:
            norm["hdl_mmol_l"] = convert_cholesterol_to_mmol_l(o.value, o.unit)
    except UnitConversionError:
        pass
    try:
        if (o := ctx.get_obs("ldl_cholesterol")) is not None:
            norm["ldl_mmol_l"] = convert_cholesterol_to_mmol_l(o.value, o.unit)
    except UnitConversionError:
        pass
    if (o := ctx.get_obs("egfr")) is not None:
        norm["egfr"] = float(o.value)
    if (o := ctx.get_obs("hs_crp")) is not None:
        norm["hs_crp"] = float(o.value)

    if latest_bc is not None:
        norm["body_comp_method"] = latest_bc.method_type
        norm["fat_mass_kg"] = latest_bc.fat_mass_kg
        norm["fat_free_mass_kg"] = latest_bc.fat_free_mass_kg
        norm["body_fat_pct"] = latest_bc.body_fat_percentage
        norm["skeletal_muscle_mass_kg"] = latest_bc.skeletal_muscle_mass_kg
        norm["visceral_adipose_estimate"] = latest_bc.visceral_adipose_estimate

    audit_raw = {
        "profile": {
            "height_cm": profile.height_cm if profile else None,
            "biological_sex": profile.biological_sex if profile else "not_provided",
            "ethnicity_reference": profile.ethnicity_reference if profile else "not_provided",
            "european_risk_region": profile.european_risk_region if profile else "not_provided",
        },
        "measurements": [
            {
                "measurement_type": m.measurement_type,
                "value": m.value,
                "unit": m.unit,
                "measured_at": m.measured_at,
            }
            for m in measurements
        ],
        "body_comp_records": [
            {
                "measured_at": bc.measured_at,
                "method_type": bc.method_type,
                "total_body_mass_kg": bc.total_body_mass_kg,
                "fat_mass_kg": bc.fat_mass_kg,
                "fat_free_mass_kg": bc.fat_free_mass_kg,
            }
            for bc in body_comps
        ],
        "lab_results": [
            {
                "marker_code": l.marker_code,
                "value": l.value,
                "unit": l.unit,
                "collected_at": l.collected_at,
                "fasting_status": l.fasting_status,
            }
            for l in labs
        ],
    }

    return ctx, norm, audit_raw


def run_full_assessment(db: Session, user_id: str) -> Assessment:
    """Execute end-to-end physiological assessment, updating indicator history and FSM alerts."""
    now = datetime.now(timezone.utc)
    ctx, norm, audit_raw = build_user_calculation_context(db, user_id)

    # 1. Data quality audit
    dq_report = run_data_quality_audit(
        profile=audit_raw["profile"],
        measurements=audit_raw["measurements"],
        body_comp_records=audit_raw["body_comp_records"],
        lab_results=audit_raw["lab_results"],
        now=now,
    )
    dq_dict = dq_report.to_dict()

    # 2. Calculate all scientific indicators & assign indicator-specific reference statuses
    calc_results = calculate_all_indicators(ctx)
    indicator_snapshot: dict[str, Any] = {}
    indicator_values: dict[str, float | None] = {}
    individual_findings: list[dict[str, Any]] = []
    highest_status = UniversalStatus.UNKNOWN.value

    for ind_id, out in calc_results.items():
        eval_out = evaluate_indicator_value(
            ind_id,
            out.value,
            sex=ctx.biological_sex,
            age_years=ctx.age_years,
        )
        out.status = eval_out.status.value
        indicator_values[ind_id] = out.value

        if STATUS_PRIORITY.get(out.status, 0) > STATUS_PRIORITY.get(highest_status, 0):
            highest_status = out.status

        indicator_snapshot[ind_id] = {
            "indicator_id": ind_id,
            "name": out.metadata.name,
            "name_fr": out.metadata.name_fr,
            "category": out.metadata.category,
            "value": out.value,
            "unit": out.unit,
            "calculable": out.calculable,
            "status": out.status,
            "status_label_en": eval_out.label_en,
            "status_label_fr": eval_out.label_fr,
            "has_validated_threshold": eval_out.has_validated_threshold,
            "reference_category": eval_out.reference_category,
            "reference_bands": serialize_threshold_bands(
                ind_id, sex=ctx.biological_sex, age_years=ctx.age_years
            ),
            "confidence": out.confidence,
            "formula": out.metadata.formula,
            "inputs_used": out.inputs_used,
            "missing_inputs": out.missing_inputs,
            "warnings": out.warnings,
            "explanation_en": out.explanation_en,
            "explanation_fr": out.explanation_fr,
            "scientific_reference": out.metadata.scientific_reference,
            "reference_id": eval_out.reference_id or out.metadata.reference_id,
            "limitations": out.metadata.limitations,
            "limitations_fr": out.metadata.limitations_fr,
            "observation_date": out.observation_date.isoformat() if out.observation_date else None,
        }

        # Persist calculated indicator value for historical tracking
        if out.calculable:
            db.add(
                IndicatorResult(
                    user_id=user_id,
                    indicator_id=ind_id,
                    calculated_at=now,
                    observation_date=out.observation_date,
                    value=out.value,
                    unit=out.unit,
                    status=out.status,
                    confidence=out.confidence,
                    calculation_version=out.metadata.calculation_version,
                    inputs_used=out.inputs_used,
                    missing_inputs=out.missing_inputs,
                    warnings=out.warnings,
                    reference_id=eval_out.reference_id or out.metadata.reference_id,
                    explanation=out.explanation_en,
                )
            )

        # Feed individual FSM alert signal for indicators with validated thresholds
        if out.calculable and eval_out.has_validated_threshold:
            target_state = map_universal_status_to_alert_state(out.status)
            if out.status in {
                UniversalStatus.WATCH.value,
                UniversalStatus.ABNORMAL.value,
                UniversalStatus.CONCERNING.value,
                UniversalStatus.URGENT.value,
            }:
                individual_findings.append(
                    {
                        "variable": ind_id,
                        "name_en": out.metadata.name,
                        "name_fr": out.metadata.name_fr,
                        "value": out.value,
                        "unit": out.unit,
                        "status": out.status,
                        "label_en": eval_out.label_en,
                        "label_fr": eval_out.label_fr,
                        "reference": eval_out.reference_citation or out.metadata.scientific_reference,
                        "reference_category": eval_out.reference_category,
                    }
                )
            apply_alert_signal(
                db,
                user_id,
                AlertSignal(
                    rule_id=f"IND_{ind_id.upper()}",
                    alert_key=f"ind:{ind_id}",
                    alert_type="individual",
                    target_state=target_state,
                    severity=out.status,
                    title_en=f"{out.metadata.name}: {eval_out.label_en}",
                    title_fr=f"{out.metadata.name_fr} : {eval_out.label_fr}",
                    message_en=(
                        f"Your {out.metadata.name} ({out.value} {out.unit}) falls in '{eval_out.label_en}'. "
                        "Discuss persistent abnormal findings with a healthcare professional."
                    ),
                    message_fr=(
                        f"Votre {out.metadata.name_fr} ({out.value} {out.unit}) se situe dans « {eval_out.label_fr} ». "
                        "Discutez de tout résultat anormal persistant avec un professionnel de santé."
                    ),
                    explanation_en=out.explanation_en,
                    explanation_fr=out.explanation_fr,
                    triggered_variables={ind_id: out.value, **out.inputs_used},
                    thresholds_used={
                        "band": eval_out.label_en,
                        "lower": eval_out.matched_band.lower_bound if eval_out.matched_band else None,
                        "upper": eval_out.matched_band.upper_bound if eval_out.matched_band else None,
                        "category": eval_out.reference_category,
                    },
                    scientific_reference=eval_out.reference_citation or out.metadata.scientific_reference,
                    classification_type=eval_out.reference_category or "screening_threshold",
                ),
            )

    # 3. Direct clinical markers evaluated against reference registry (HbA1c, FPG, BP, TG, LDL, HDL, WC, eGFR, hs-CRP)
    direct_markers = [
        ("waist_circumference", norm.get("waist_cm"), "cm", "Waist Circumference", "Tour de Taille"),
        ("systolic_bp", norm.get("systolic_bp_mmhg"), "mmHg", "Systolic Blood Pressure", "Pression Artérielle Systolique"),
        ("diastolic_bp", norm.get("diastolic_bp_mmhg"), "mmHg", "Diastolic Blood Pressure", "Pression Artérielle Diastolique"),
        ("hba1c", norm.get("hba1c_pct"), "%", "HbA1c", "HbA1c"),
        ("fasting_glucose", norm.get("fasting_glucose_mmol_l"), "mmol/L", "Fasting Glucose", "Glycémie à Jeun"),
        ("triglycerides", norm.get("triglycerides_mmol_l"), "mmol/L", "Triglycerides", "Triglycérides"),
        ("ldl_cholesterol", norm.get("ldl_mmol_l"), "mmol/L", "LDL Cholesterol", "Cholestérol LDL"),
        ("hdl_cholesterol", norm.get("hdl_mmol_l"), "mmol/L", "HDL Cholesterol", "Cholestérol HDL"),
        ("egfr", norm.get("egfr"), "mL/min/1.73m²", "Estimated GFR (eGFR)", "DFG Estimé (DFGe)"),
        ("hs_crp", norm.get("hs_crp"), "mg/L", "High-Sensitivity CRP (hs-CRP)", "CRP Ultrasensible (hs-CRP)"),
    ]
    for code, val, unit, name_en, name_fr in direct_markers:
        if val is None:
            continue
        eval_out = evaluate_indicator_value(code, val, sex=ctx.biological_sex, age_years=ctx.age_years)
        if not eval_out.has_validated_threshold:
            continue
        if STATUS_PRIORITY.get(eval_out.status.value, 0) > STATUS_PRIORITY.get(highest_status, 0):
            highest_status = eval_out.status.value
        if eval_out.status != UniversalStatus.FAVORABLE:
            individual_findings.append(
                {
                    "variable": code,
                    "name_en": name_en,
                    "name_fr": name_fr,
                    "value": round(float(val), 2),
                    "unit": unit,
                    "status": eval_out.status.value,
                    "label_en": eval_out.label_en,
                    "label_fr": eval_out.label_fr,
                    "reference": eval_out.reference_citation,
                    "reference_category": eval_out.reference_category,
                }
            )
        apply_alert_signal(
            db,
            user_id,
            AlertSignal(
                rule_id=f"DIRECT_{code.upper()}",
                alert_key=f"direct:{code}",
                alert_type="individual",
                target_state=map_universal_status_to_alert_state(eval_out.status.value),
                severity=eval_out.status.value,
                title_en=f"{name_en}: {eval_out.label_en}",
                title_fr=f"{name_fr} : {eval_out.label_fr}",
                message_en=(
                    f"Your {name_en} ({val:.2f} {unit}) is classified as '{eval_out.label_en}'. "
                    "Review with your healthcare professional in clinical context."
                ),
                message_fr=(
                    f"Votre {name_fr} ({val:.2f} {unit}) est classé « {eval_out.label_fr} ». "
                    "À discuter avec votre professionnel de santé selon votre contexte clinique."
                ),
                explanation_en=f"Evaluated against {eval_out.reference_citation or 'scientific reference'}.",
                explanation_fr=f"Évalué selon {eval_out.reference_citation or 'la référence scientifique'}.",
                triggered_variables={code: round(float(val), 2), "unit": unit},
                thresholds_used={
                    "band": eval_out.label_en,
                    "lower": eval_out.matched_band.lower_bound if eval_out.matched_band else None,
                    "upper": eval_out.matched_band.upper_bound if eval_out.matched_band else None,
                },
                scientific_reference=eval_out.reference_citation or "",
                classification_type=eval_out.reference_category or "screening_threshold",
            ),
        )

    # 4. Authoritative single-variable URGENT criteria
    urgent_findings = evaluate_urgent_criteria(norm)
    for uf in urgent_findings:
        highest_status = UniversalStatus.URGENT.value
        apply_alert_signal(
            db,
            user_id,
            AlertSignal(
                rule_id=uf.rule_id,
                alert_key=uf.alert_key,
                alert_type="urgent",
                target_state=AlertState.CRITICAL,
                severity=UniversalStatus.URGENT.value,
                title_en=uf.title_en,
                title_fr=uf.title_fr,
                message_en=uf.message_en,
                message_fr=uf.message_fr,
                explanation_en=uf.explanation_en,
                explanation_fr=uf.explanation_fr,
                triggered_variables={uf.variable: uf.value, "unit": uf.unit},
                thresholds_used={"criterion": uf.threshold_description},
                scientific_reference=uf.scientific_reference,
                classification_type=uf.classification_type,
            ),
        )

    # 5. Combined multi-factor rules (strictly avoiding double-counting)
    combined_findings_objs = evaluate_combined_rules(
        normalized_inputs=norm,
        indicator_values=indicator_values,
        sex=ctx.biological_sex,
    )
    combined_findings: list[dict[str, Any]] = []
    for cf in combined_findings_objs:
        if STATUS_PRIORITY.get(cf.rule.severity, 0) > STATUS_PRIORITY.get(highest_status, 0):
            highest_status = cf.rule.severity
        combined_findings.append(
            {
                "rule_id": cf.rule.rule_id,
                "name_en": cf.rule.name,
                "name_fr": cf.rule.name_fr,
                "severity": cf.rule.severity,
                "domain_count": cf.domain_count,
                "matched_domains": cf.matched_domains,
                "message_en": cf.rule.alert_message_en,
                "message_fr": cf.rule.alert_message_fr,
                "explanation_en": cf.rule.explanation_en,
                "explanation_fr": cf.rule.explanation_fr,
                "triggered_variables": cf.triggered_variables,
                "thresholds_used": cf.thresholds_used,
                "scientific_reference": cf.rule.scientific_reference,
                "evidence_level": cf.rule.evidence_level,
                "classification_type": cf.rule.classification_type,
            }
        )
        apply_alert_signal(
            db,
            user_id,
            AlertSignal(
                rule_id=cf.rule.rule_id,
                alert_key=f"comb:{cf.rule.rule_id.lower()}",
                alert_type="combined",
                target_state=map_universal_status_to_alert_state(cf.rule.severity),
                severity=cf.rule.severity,
                title_en=cf.rule.name,
                title_fr=cf.rule.name_fr,
                message_en=cf.rule.alert_message_en,
                message_fr=cf.rule.alert_message_fr,
                explanation_en=cf.rule.explanation_en,
                explanation_fr=cf.rule.explanation_fr,
                triggered_variables=cf.triggered_variables,
                thresholds_used=cf.thresholds_used,
                scientific_reference=cf.rule.scientific_reference,
                classification_type=cf.rule.classification_type,
            ),
        )

    assessment = Assessment(
        user_id=user_id,
        assessed_at=now,
        overall_status=highest_status,
        overall_confidence=dq_report.overall_confidence,
        indicator_snapshot=indicator_snapshot,
        individual_findings=individual_findings,
        combined_findings=combined_findings,
        data_quality_report=dq_dict,
        missing_priority_data=dq_report.missing_priority_data,
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment


def run_and_persist_optimization(db: Session, user_id: str) -> OptimizationResult:
    """Run multi-objective target optimization for a user and persist the result."""
    ctx, norm, _ = build_user_calculation_context(db, user_id)
    calc_results = calculate_all_indicators(ctx)
    rfm_val = calc_results["rfm"].value if "rfm" in calc_results else None
    non_hdl_val = calc_results["non_hdl_cholesterol"].value if "non_hdl_cholesterol" in calc_results else None

    vo2_obs = ctx.get_obs("vo2max")
    grip_obs = ctx.get_obs("grip_strength")

    opt = run_target_optimization(
        sex=ctx.biological_sex,
        age_years=ctx.age_years,
        height_cm=norm.get("height_cm"),
        weight_kg=norm.get("weight_kg"),
        waist_cm=norm.get("waist_cm"),
        fat_mass_kg=norm.get("fat_mass_kg"),
        fat_free_mass_kg=norm.get("fat_free_mass_kg"),
        body_fat_pct=norm.get("body_fat_pct"),
        skeletal_muscle_mass_kg=norm.get("skeletal_muscle_mass_kg"),
        visceral_adipose_estimate=norm.get("visceral_adipose_estimate"),
        body_comp_method=norm.get("body_comp_method"),
        rfm_pct=rfm_val,
        systolic_bp=norm.get("systolic_bp_mmhg"),
        diastolic_bp=norm.get("diastolic_bp_mmhg"),
        fasting_glucose_mmol=norm.get("fasting_glucose_mmol_l"),
        hba1c_pct=norm.get("hba1c_pct"),
        non_hdl_mmol=non_hdl_val,
        triglycerides_mmol=norm.get("triglycerides_mmol_l"),
        hdl_mmol=norm.get("hdl_mmol_l"),
        vo2max=vo2_obs.value if vo2_obs else None,
        grip_strength=grip_obs.value if grip_obs else None,
    )

    row = OptimizationResult(
        user_id=user_id,
        status=opt.status,
        confidence_level=opt.confidence_level,
        summary_message_en=opt.summary_message_en,
        summary_message_fr=opt.summary_message_fr,
        current_state_vector=opt.current_state_vector,
        weight_range=opt.weight_range,
        body_composition_targets=opt.body_composition_targets,
        pareto_frontier=opt.pareto_frontier,
        forbes_projection=opt.forbes_projection,
        uncertainty_analysis=opt.uncertainty_analysis,
        missing_inputs=opt.missing_inputs,
        limitations=opt.limitations,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
