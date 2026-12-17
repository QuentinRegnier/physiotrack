"""Structured Import/Export service supporting CSV, JSON, and RENPHO MorphoScan CSV exports.

All imports support a mandatory preview/verification step before committing records to PostgreSQL.
No unverified Bluetooth or proprietary cloud API is fabricated; RENPHO MorphoScan Base is supported
honestly via manual entry and structured CSV export import.
"""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.models.clinical import ClinicalRecord, MedicalEvent, Medication
from app.models.labs import LaboratoryResult
from app.models.measurements import BodyCompositionMeasurement, Measurement
from app.models.system import ImportJob
from app.models.user import User, UserProfile


def _parse_iso_dt(raw: str | None) -> datetime:
    if not raw:
        return datetime.now(timezone.utc)
    s = raw.strip()
    for fmt in (
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y",
        "%m/%d/%Y %H:%M",
        "%m/%d/%Y",
    ):
        try:
            dt = datetime.strptime(s, fmt)
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return datetime.now(timezone.utc)


def _to_float(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip().replace("%", "").replace("kg", "").replace("cm", "").replace(",", ".").strip()
    if not s or s.lower() in {"na", "n/a", "null", "none", "-", "--"}:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def preview_import_payload(format_type: str, content: str) -> dict[str, Any]:
    """Parse and validate CSV, JSON, or RENPHO MorphoScan CSV without writing to DB."""
    measurements: list[dict[str, Any]] = []
    body_comp: list[dict[str, Any]] = []
    labs: list[dict[str, Any]] = []
    warnings: list[str] = []

    if format_type == "json":
        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            return {"valid": False, "warnings": [f"Invalid JSON: {exc}"], "measurements": [], "body_composition": [], "labs": []}

        for m in payload.get("measurements", []):
            val = _to_float(m.get("value"))
            if val is None or not m.get("measurement_type") or not m.get("unit"):
                warnings.append(f"Skipped invalid measurement entry: {m}")
                continue
            measurements.append(
                {
                    "measurement_type": str(m["measurement_type"]),
                    "value": val,
                    "unit": str(m["unit"]),
                    "measured_at": _parse_iso_dt(m.get("measured_at")).isoformat(),
                    "source_category": m.get("source_category", "IMPORTED"),
                    "measurement_method": m.get("measurement_method"),
                    "device_or_lab": m.get("device_or_lab"),
                    "notes": m.get("notes"),
                }
            )
        for bc in payload.get("body_composition", []):
            body_comp.append(
                {
                    "measured_at": _parse_iso_dt(bc.get("measured_at")).isoformat(),
                    "method_type": bc.get("method_type", "bia_other"),
                    "origin_kind": bc.get("origin_kind", "device_estimate"),
                    "source_category": bc.get("source_category", "IMPORTED"),
                    "device_or_lab": bc.get("device_or_lab"),
                    "total_body_mass_kg": _to_float(bc.get("total_body_mass_kg")),
                    "body_fat_percentage": _to_float(bc.get("body_fat_percentage")),
                    "fat_mass_kg": _to_float(bc.get("fat_mass_kg")),
                    "fat_free_mass_kg": _to_float(bc.get("fat_free_mass_kg")),
                    "lean_mass_kg": _to_float(bc.get("lean_mass_kg")),
                    "skeletal_muscle_mass_kg": _to_float(bc.get("skeletal_muscle_mass_kg")),
                    "visceral_adipose_estimate": _to_float(bc.get("visceral_adipose_estimate")),
                    "total_body_water_pct": _to_float(bc.get("total_body_water_pct")),
                    "bone_mass_kg": _to_float(bc.get("bone_mass_kg")),
                }
            )
        for lab in payload.get("labs", []):
            val = _to_float(lab.get("value"))
            if val is None or not lab.get("marker_code") or not lab.get("unit"):
                warnings.append(f"Skipped invalid lab entry: {lab}")
                continue
            labs.append(
                {
                    "category": lab.get("category", "other"),
                    "marker_code": str(lab["marker_code"]),
                    "marker_name": lab.get("marker_name"),
                    "value": val,
                    "unit": str(lab["unit"]),
                    "collected_at": _parse_iso_dt(lab.get("collected_at")).isoformat(),
                    "fasting_status": lab.get("fasting_status", "not_provided"),
                    "laboratory_name": lab.get("laboratory_name"),
                    "ref_lower": _to_float(lab.get("ref_lower")),
                    "ref_upper": _to_float(lab.get("ref_upper")),
                    "source_category": "IMPORTED",
                }
            )

    elif format_type == "renpho_csv":
        reader = csv.DictReader(io.StringIO(content))
        for idx, row in enumerate(reader, start=2):
            norm_row = {k.strip().lower(): v for k, v in row.items() if k}
            dt_str = (
                norm_row.get("time of measurement")
                or norm_row.get("date")
                or norm_row.get("timestamp")
            )
            wt = _to_float(norm_row.get("weight(kg)") or norm_row.get("weight"))
            bf = _to_float(norm_row.get("body fat(%)") or norm_row.get("body fat"))
            ffm = _to_float(norm_row.get("fat-free body weight(kg)") or norm_row.get("fat-free mass"))
            smm = _to_float(norm_row.get("skeletal muscle(%)") or norm_row.get("muscle mass(kg)"))
            visc = _to_float(norm_row.get("visceral fat"))
            water = _to_float(norm_row.get("body water(%)"))
            bone = _to_float(norm_row.get("bone mass(kg)"))
            if wt is None and bf is None:
                warnings.append(f"Row {idx}: missing weight and body fat; skipped.")
                continue
            fm = round(wt * bf / 100.0, 2) if (wt is not None and bf is not None) else None
            if ffm is None and wt is not None and fm is not None:
                ffm = round(wt - fm, 2)
            body_comp.append(
                {
                    "measured_at": _parse_iso_dt(dt_str).isoformat(),
                    "method_type": "renpho_morphoscan_base",
                    "origin_kind": "device_estimate",
                    "source_category": "DEVICE",
                    "device_or_lab": "RENPHO MorphoScan Base (CSV import)",
                    "total_body_mass_kg": wt,
                    "body_fat_percentage": bf,
                    "fat_mass_kg": fm,
                    "fat_free_mass_kg": ffm,
                    "skeletal_muscle_mass_kg": smm if (smm and smm < 75 and "muscle mass" in " ".join(norm_row.keys())) else None,
                    "visceral_adipose_estimate": visc,
                    "visceral_adipose_unit": "proprietary_index",
                    "total_body_water_pct": water,
                    "bone_mass_kg": bone,
                }
            )
            if wt is not None:
                measurements.append(
                    {
                        "measurement_type": "weight",
                        "value": wt,
                        "unit": "kg",
                        "measured_at": _parse_iso_dt(dt_str).isoformat(),
                        "source_category": "DEVICE",
                        "measurement_method": "bia_scale",
                        "device_or_lab": "RENPHO MorphoScan Base",
                    }
                )
        warnings.append(
            "RENPHO MorphoScan values are BIA device estimates (not equivalent to DXA/MRI) and are tagged as DEVICE estimates."
        )

    elif format_type == "csv":
        reader = csv.DictReader(io.StringIO(content))
        for idx, row in enumerate(reader, start=2):
            norm_row = {k.strip().lower(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}
            record_kind = norm_row.get("record_type", "measurement").lower()
            val = _to_float(norm_row.get("value"))
            if val is None:
                warnings.append(f"Row {idx}: missing numeric value; skipped.")
                continue
            if record_kind == "lab":
                labs.append(
                    {
                        "category": norm_row.get("category", "other"),
                        "marker_code": norm_row.get("marker_code") or norm_row.get("type", "custom"),
                        "value": val,
                        "unit": norm_row.get("unit", ""),
                        "collected_at": _parse_iso_dt(norm_row.get("date") or norm_row.get("collected_at")).isoformat(),
                        "fasting_status": norm_row.get("fasting_status", "not_provided"),
                        "laboratory_name": norm_row.get("device_or_lab"),
                        "source_category": "IMPORTED",
                    }
                )
            else:
                measurements.append(
                    {
                        "measurement_type": norm_row.get("measurement_type") or norm_row.get("type", "weight"),
                        "value": val,
                        "unit": norm_row.get("unit", "kg"),
                        "measured_at": _parse_iso_dt(norm_row.get("date") or norm_row.get("measured_at")).isoformat(),
                        "source_category": "IMPORTED",
                        "device_or_lab": norm_row.get("device_or_lab"),
                        "notes": norm_row.get("notes"),
                    }
                )
    else:
        return {"valid": False, "warnings": [f"Unsupported format: {format_type}"], "measurements": [], "body_composition": [], "labs": []}

    return {
        "valid": True,
        "format_type": format_type,
        "counts": {
            "measurements": len(measurements),
            "body_composition": len(body_comp),
            "labs": len(labs),
        },
        "measurements": measurements,
        "body_composition": body_comp,
        "labs": labs,
        "warnings": warnings,
    }


def commit_verified_import(
    db: Session,
    user_id: str,
    *,
    format_type: str,
    filename: str | None,
    measurements: list[dict[str, Any]],
    body_composition: list[dict[str, Any]],
    labs: list[dict[str, Any]],
    warnings: list[str] | None = None,
) -> ImportJob:
    """Persist user-verified imported records and create an auditable ImportJob."""
    imported = 0
    for m in measurements:
        db.add(
            Measurement(
                user_id=user_id,
                measurement_type=m["measurement_type"],
                value=float(m["value"]),
                unit=m["unit"],
                measured_at=_parse_iso_dt(m.get("measured_at")),
                source_category=m.get("source_category", "IMPORTED"),
                measurement_method=m.get("measurement_method"),
                device_or_lab=m.get("device_or_lab"),
                notes=m.get("notes"),
            )
        )
        imported += 1

    for bc in body_composition:
        db.add(
            BodyCompositionMeasurement(
                user_id=user_id,
                measured_at=_parse_iso_dt(bc.get("measured_at")),
                method_type=bc.get("method_type", "bia_other"),
                origin_kind=bc.get("origin_kind", "device_estimate"),
                source_category=bc.get("source_category", "IMPORTED"),
                device_or_lab=bc.get("device_or_lab"),
                total_body_mass_kg=bc.get("total_body_mass_kg"),
                body_fat_percentage=bc.get("body_fat_percentage"),
                fat_mass_kg=bc.get("fat_mass_kg"),
                fat_free_mass_kg=bc.get("fat_free_mass_kg"),
                lean_mass_kg=bc.get("lean_mass_kg"),
                skeletal_muscle_mass_kg=bc.get("skeletal_muscle_mass_kg"),
                visceral_adipose_estimate=bc.get("visceral_adipose_estimate"),
                visceral_adipose_unit=bc.get("visceral_adipose_unit"),
                total_body_water_pct=bc.get("total_body_water_pct"),
                bone_mass_kg=bc.get("bone_mass_kg"),
            )
        )
        imported += 1

    for lab in labs:
        db.add(
            LaboratoryResult(
                user_id=user_id,
                category=lab.get("category", "other"),
                marker_code=lab["marker_code"],
                marker_name=lab.get("marker_name"),
                value=float(lab["value"]),
                unit=lab["unit"],
                collected_at=_parse_iso_dt(lab.get("collected_at")),
                fasting_status=lab.get("fasting_status", "not_provided"),
                laboratory_name=lab.get("laboratory_name"),
                ref_lower=lab.get("ref_lower"),
                ref_upper=lab.get("ref_upper"),
                source_category=lab.get("source_category", "IMPORTED"),
            )
        )
        imported += 1

    job = ImportJob(
        user_id=user_id,
        format_type=format_type,
        filename=filename,
        status="committed",
        records_imported=imported,
        records_skipped=0,
        warnings=warnings or [],
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def export_user_data_json(db: Session, user: User) -> dict[str, Any]:
    """Complete GDPR-compliant portable JSON export of all user physiological data."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    measurements = (
        db.query(Measurement)
        .filter(Measurement.user_id == user.id, Measurement.is_deleted.is_(False))
        .order_by(Measurement.measured_at.asc())
        .all()
    )
    body_comp = (
        db.query(BodyCompositionMeasurement)
        .filter(BodyCompositionMeasurement.user_id == user.id, BodyCompositionMeasurement.is_deleted.is_(False))
        .order_by(BodyCompositionMeasurement.measured_at.asc())
        .all()
    )
    labs = (
        db.query(LaboratoryResult)
        .filter(LaboratoryResult.user_id == user.id, LaboratoryResult.is_deleted.is_(False))
        .order_by(LaboratoryResult.collected_at.asc())
        .all()
    )
    clinical = (
        db.query(ClinicalRecord)
        .filter(ClinicalRecord.user_id == user.id, ClinicalRecord.is_deleted.is_(False))
        .all()
    )
    meds = (
        db.query(Medication)
        .filter(Medication.user_id == user.id, Medication.is_deleted.is_(False))
        .all()
    )
    events = (
        db.query(MedicalEvent)
        .filter(MedicalEvent.user_id == user.id, MedicalEvent.is_deleted.is_(False))
        .all()
    )

    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "platform": "PhysioTrack",
        "user": {"email": user.email, "full_name": user.full_name},
        "profile": {
            "date_of_birth": profile.date_of_birth.isoformat() if (profile and profile.date_of_birth) else None,
            "biological_sex": profile.biological_sex if profile else "not_provided",
            "gender_identity": profile.gender_identity if profile else None,
            "height_cm": profile.height_cm if profile else None,
            "ethnicity_reference": profile.ethnicity_reference if profile else "not_provided",
            "european_risk_region": profile.european_risk_region if profile else "not_provided",
            "smoking_status": profile.smoking_status if profile else "not_provided",
        },
        "measurements": [
            {
                "id": m.id,
                "measurement_type": m.measurement_type,
                "value": m.value,
                "unit": m.unit,
                "measured_at": m.measured_at.isoformat(),
                "source_category": m.source_category,
                "measurement_method": m.measurement_method,
                "device_or_lab": m.device_or_lab,
                "notes": m.notes,
            }
            for m in measurements
        ],
        "body_composition": [
            {
                "id": bc.id,
                "measured_at": bc.measured_at.isoformat(),
                "method_type": bc.method_type,
                "origin_kind": bc.origin_kind,
                "total_body_mass_kg": bc.total_body_mass_kg,
                "body_fat_percentage": bc.body_fat_percentage,
                "fat_mass_kg": bc.fat_mass_kg,
                "fat_free_mass_kg": bc.fat_free_mass_kg,
                "skeletal_muscle_mass_kg": bc.skeletal_muscle_mass_kg,
                "visceral_adipose_estimate": bc.visceral_adipose_estimate,
                "bone_mass_kg": bc.bone_mass_kg,
                "source_category": bc.source_category,
                "device_or_lab": bc.device_or_lab,
            }
            for bc in body_comp
        ],
        "labs": [
            {
                "id": l.id,
                "category": l.category,
                "marker_code": l.marker_code,
                "marker_name": l.marker_name,
                "value": l.value,
                "unit": l.unit,
                "ref_lower": l.ref_lower,
                "ref_upper": l.ref_upper,
                "collected_at": l.collected_at.isoformat(),
                "fasting_status": l.fasting_status,
                "laboratory_name": l.laboratory_name,
                "source_category": l.source_category,
            }
            for l in labs
        ],
        "clinical_records": [
            {
                "record_type": c.record_type,
                "condition_name": c.condition_name,
                "diagnosis_status": c.diagnosis_status,
                "onset_date": c.onset_date.isoformat() if c.onset_date else None,
            }
            for c in clinical
        ],
        "medications": [
            {"name": md.name, "drug_class": md.drug_class, "dose": md.dose, "is_active": md.is_active}
            for md in meds
        ],
        "medical_events": [
            {"event_type": ev.event_type, "title": ev.title, "event_date": ev.event_date.isoformat()}
            for ev in events
        ],
    }


def export_user_data_csv(db: Session, user: User) -> str:
    """Flat CSV export of measurements and laboratory results preserving raw units and provenance."""
    data = export_user_data_json(db, user)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["record_type", "date", "category", "code", "value", "unit", "fasting_status", "source_category", "device_or_lab", "notes"]
    )
    for m in data["measurements"]:
        writer.writerow(
            ["measurement", m["measured_at"], "anthropometry_vitals", m["measurement_type"], m["value"], m["unit"], "", m["source_category"], m["device_or_lab"] or "", m["notes"] or ""]
        )
    for l in data["labs"]:
        writer.writerow(
            ["lab", l["collected_at"], l["category"], l["marker_code"], l["value"], l["unit"], l["fasting_status"], l["source_category"], l["laboratory_name"] or "", ""]
        )
    return buf.getvalue()
