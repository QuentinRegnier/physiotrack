"""Data Export (JSON, CSV, bilingual PDF) and Verified Import (CSV, JSON, RENPHO CSV) endpoints."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse, Response
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.alerts import Alert
from app.models.labs import LaboratoryResult
from app.models.measurements import BodyCompositionMeasurement, Measurement
from app.models.system import Assessment, ImportJob, OptimizationResult
from app.models.user import User, UserProfile, UserSettings
from app.references.registry import SCIENTIFIC_REFERENCES
from app.reports.pdf_generator import generate_clinical_pdf_report
from app.schemas.scientific import ImportCommitRequest, ImportPreviewRequest
from app.security.dependencies import get_current_user, record_audit_log
from app.services.assessment_service import run_and_persist_optimization, run_full_assessment
from app.services.import_export import (
    commit_verified_import,
    export_user_data_csv,
    export_user_data_json,
    preview_import_payload,
)

router = APIRouter(tags=["Import & Export"])


@router.get("/export/json")
def export_json(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    payload = export_user_data_json(db, current_user)
    record_audit_log(db, user_id=current_user.id, action="export_json", resource_type="export")
    db.commit()
    return JSONResponse(
        content=payload,
        headers={"Content-Disposition": 'attachment; filename="physiotrack-export.json"'},
    )


@router.get("/export/csv")
def export_csv(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    csv_text = export_user_data_csv(db, current_user)
    record_audit_log(db, user_id=current_user.id, action="export_csv", resource_type="export")
    db.commit()
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="physiotrack-export.csv"'},
    )


@router.get("/export/pdf")
def export_pdf(
    lang: str | None = Query(default=None, pattern="^(en|fr)$"),
    section: str = Query(
        default="full",
        pattern="^(full|labs|measurements|body_composition|cardiovascular)$",
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a clinical-grade bilingual (EN/FR) PDF report (full or section-specific longitudinal evolution)."""
    settings_row = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    eff_lang = lang or (settings_row.language if settings_row else "en")

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    assessment = (
        db.query(Assessment)
        .filter(Assessment.user_id == current_user.id)
        .order_by(Assessment.assessed_at.desc())
        .first()
    )
    if assessment is None:
        assessment = run_full_assessment(db, current_user.id)

    optimization = None
    active_alerts: list[Alert] = []
    if section == "full":
        optimization = (
            db.query(OptimizationResult)
            .filter(OptimizationResult.user_id == current_user.id)
            .order_by(OptimizationResult.computed_at.desc())
            .first()
        )
        if optimization is None:
            optimization = run_and_persist_optimization(db, current_user.id)

        active_alerts = (
            db.query(Alert)
            .filter(Alert.user_id == current_user.id, Alert.is_active.is_(True))
            .all()
        )

    labs_history: list[dict] = []
    if section in ("full", "labs"):
        lab_rows = (
            db.query(LaboratoryResult)
            .filter(LaboratoryResult.user_id == current_user.id)
            .order_by(LaboratoryResult.collected_at.asc())
            .all()
        )
        labs_history = [
            {
                "category": r.category,
                "marker_code": r.marker_code,
                "value": r.value,
                "unit": r.unit,
                "ref_lower": r.ref_lower,
                "ref_upper": r.ref_upper,
                "laboratory_name": r.laboratory_name,
                "collected_at": r.collected_at,
                "fasting_status": r.fasting_status,
            }
            for r in lab_rows
        ]

    measurements_history: list[dict] = []
    if section in ("full", "measurements", "cardiovascular"):
        m_rows = (
            db.query(Measurement)
            .filter(Measurement.user_id == current_user.id)
            .order_by(Measurement.measured_at.asc())
            .all()
        )
        measurements_history = [
            {
                "measurement_type": r.measurement_type,
                "custom_label": r.custom_label,
                "value": r.value,
                "unit": r.unit,
                "measured_at": r.measured_at,
                "device_or_lab": r.device_or_lab,
                "conditions": r.conditions,
            }
            for r in m_rows
        ]

    body_comp_history: list[dict] = []
    if section in ("full", "body_composition"):
        bc_rows = (
            db.query(BodyCompositionMeasurement)
            .filter(BodyCompositionMeasurement.user_id == current_user.id)
            .order_by(BodyCompositionMeasurement.measured_at.asc())
            .all()
        )
        body_comp_history = [
            {
                "measured_at": r.measured_at,
                "method_type": r.method_type,
                "device_or_lab": r.device_or_lab,
                "total_body_mass_kg": r.total_body_mass_kg,
                "body_fat_percentage": r.body_fat_percentage,
                "fat_mass_kg": r.fat_mass_kg,
                "fat_free_mass_kg": r.fat_free_mass_kg,
                "lean_mass_kg": r.lean_mass_kg,
                "skeletal_muscle_mass_kg": r.skeletal_muscle_mass_kg,
                "appendicular_lean_mass_kg": r.appendicular_lean_mass_kg,
                "visceral_adipose_estimate": r.visceral_adipose_estimate,
                "visceral_adipose_unit": r.visceral_adipose_unit,
                "total_body_water_pct": r.total_body_water_pct,
                "bone_mass_kg": r.bone_mass_kg,
                "phase_angle_deg": r.phase_angle_deg,
            }
            for r in bc_rows
        ]

    pdf_bytes = generate_clinical_pdf_report(
        lang=eff_lang,
        section=section,
        user_email=current_user.email,
        user_name=current_user.full_name,
        profile_data={
            "biological_sex": profile.biological_sex if profile else "not_provided",
            "date_of_birth": profile.date_of_birth.isoformat() if (profile and profile.date_of_birth) else None,
            "height_cm": profile.height_cm if profile else None,
            "smoking_status": profile.smoking_status if profile else "not_provided",
            "european_risk_region": profile.european_risk_region if profile else "not_provided",
            "ethnicity_reference": profile.ethnicity_reference if profile else "not_provided",
        },
        assessment_snapshot={
            "indicator_snapshot": assessment.indicator_snapshot,
            "data_quality_report": assessment.data_quality_report,
            "missing_priority_data": assessment.missing_priority_data,
        },
        active_alerts=[
            {
                "severity": a.severity,
                "state": a.state,
                "title_en": a.title_en,
                "title_fr": a.title_fr,
                "message_en": a.message_en,
                "message_fr": a.message_fr,
            }
            for a in active_alerts
        ],
        optimization_data=(
            {
                "status": optimization.status,
                "confidence_level": optimization.confidence_level,
                "summary_message_en": optimization.summary_message_en,
                "summary_message_fr": optimization.summary_message_fr,
                "weight_range": optimization.weight_range,
            }
            if optimization is not None
            else None
        ),
        references=[asdict(r) for r in SCIENTIFIC_REFERENCES],
        labs_history=labs_history,
        measurements_history=measurements_history,
        body_comp_history=body_comp_history,
    )

    record_audit_log(
        db,
        user_id=current_user.id,
        action="export_pdf",
        resource_type="export",
        details={"lang": eff_lang, "section": section},
    )
    db.commit()
    filename = (
        f"physiotrack-report-{eff_lang}.pdf"
        if section == "full"
        else f"physiotrack-{section}-{eff_lang}.pdf"
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/import/preview")
def import_preview(
    payload: ImportPreviewRequest,
    current_user: User = Depends(get_current_user),
):
    """Parse uploaded CSV/JSON/RENPHO MorphoScan CSV and return records for mandatory user verification."""
    return preview_import_payload(payload.format_type, payload.content)


@router.post("/import/commit")
def import_commit(
    payload: ImportCommitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Persist verified imported records and record an auditable ImportJob."""
    job = commit_verified_import(
        db,
        current_user.id,
        format_type=payload.format_type,
        filename=payload.filename,
        measurements=payload.measurements,
        body_composition=payload.body_composition,
        labs=payload.labs,
        warnings=payload.warnings,
    )
    record_audit_log(
        db,
        user_id=current_user.id,
        action="import_committed",
        resource_type="import_job",
        resource_id=job.id,
        details={"records_imported": job.records_imported, "format_type": job.format_type},
    )
    db.commit()
    return {
        "job_id": job.id,
        "status": job.status,
        "records_imported": job.records_imported,
        "warnings": job.warnings,
    }


@router.get("/imports")
def list_import_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    jobs = (
        db.query(ImportJob)
        .filter(ImportJob.user_id == current_user.id)
        .order_by(ImportJob.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": j.id,
            "created_at": j.created_at.isoformat(),
            "format_type": j.format_type,
            "filename": j.filename,
            "status": j.status,
            "records_imported": j.records_imported,
            "warnings": j.warnings,
        }
        for j in jobs
    ]
