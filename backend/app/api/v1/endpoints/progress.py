"""Longitudinal progress, multi-period aggregation, and date-to-date comparison endpoints."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.analytics.longitudinal import build_longitudinal_series, compute_body_composition_deltas
from app.database.session import get_db
from app.models.clinical import MedicalEvent
from app.models.labs import LaboratoryResult
from app.models.measurements import BodyCompositionMeasurement, Measurement
from app.models.user import User
from app.security.dependencies import get_current_user

router = APIRouter(prefix="/progress", tags=["Progress & Longitudinal History"])


def _events_for_user(db: Session, user_id: str) -> list[dict]:
    events = (
        db.query(MedicalEvent)
        .filter(MedicalEvent.user_id == user_id, MedicalEvent.is_deleted.is_(False))
        .order_by(MedicalEvent.event_date.asc())
        .all()
    )
    return [
        {
            "id": e.id,
            "event_type": e.event_type,
            "title": e.title,
            "date": e.event_date.isoformat(),
            "description": e.description,
        }
        for e in events
    ]


@router.get("/weight")
def progress_weight(
    granularity: str = Query(default="daily", pattern="^(daily|weekly|monthly|quarterly|yearly)$"),
    smoothing: int | None = Query(default=None, ge=2, le=30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Measurement)
        .filter(
            Measurement.user_id == current_user.id,
            Measurement.is_deleted.is_(False),
            Measurement.measurement_type.in_(["weight", "waist_circumference"]),
        )
        .order_by(Measurement.measured_at.asc())
        .all()
    )
    weight_recs = [
        {"observed_at": r.measured_at, "value": r.value, "unit": r.unit, "source_category": r.source_category, "method": r.measurement_method}
        for r in rows
        if r.measurement_type == "weight"
    ]
    waist_recs = [
        {"observed_at": r.measured_at, "value": r.value, "unit": r.unit, "source_category": r.source_category, "method": r.measurement_method}
        for r in rows
        if r.measurement_type == "waist_circumference"
    ]
    return {
        "weight": build_longitudinal_series(weight_recs, granularity=granularity, smoothing_window=smoothing),
        "waist_circumference": build_longitudinal_series(waist_recs, granularity=granularity, smoothing_window=smoothing),
        "annotations": _events_for_user(db, current_user.id),
    }


@router.get("/body-composition")
def progress_body_composition(
    granularity: str = Query(default="daily", pattern="^(daily|weekly|monthly|quarterly|yearly)$"),
    smoothing: int | None = Query(default=None, ge=2, le=30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(BodyCompositionMeasurement)
        .filter(BodyCompositionMeasurement.user_id == current_user.id, BodyCompositionMeasurement.is_deleted.is_(False))
        .order_by(BodyCompositionMeasurement.measured_at.asc())
        .all()
    )
    raw_dicts = [
        {
            "measured_at": r.measured_at,
            "method_type": r.method_type,
            "total_body_mass_kg": r.total_body_mass_kg,
            "body_fat_percentage": r.body_fat_percentage,
            "fat_mass_kg": r.fat_mass_kg,
            "fat_free_mass_kg": r.fat_free_mass_kg,
            "lean_mass_kg": r.lean_mass_kg,
            "skeletal_muscle_mass_kg": r.skeletal_muscle_mass_kg,
            "visceral_adipose_estimate": r.visceral_adipose_estimate,
            "visceral_adipose_unit": r.visceral_adipose_unit,
        }
        for r in rows
    ]
    series = {}
    for field, unit in [
        ("body_fat_percentage", "%"),
        ("fat_mass_kg", "kg"),
        ("fat_free_mass_kg", "kg"),
        ("skeletal_muscle_mass_kg", "kg"),
        ("visceral_adipose_estimate", "index"),
    ]:
        recs = [
            {"observed_at": r.measured_at, "value": getattr(r, field), "unit": unit, "method": r.method_type, "source_category": r.source_category}
            for r in rows
            if getattr(r, field) is not None
        ]
        series[field] = build_longitudinal_series(recs, granularity=granularity, smoothing_window=smoothing)

    return {
        "series": series,
        "deltas": compute_body_composition_deltas(raw_dicts),
        "annotations": _events_for_user(db, current_user.id),
    }


@router.get("/metabolic")
def progress_metabolic(
    granularity: str = Query(default="monthly", pattern="^(daily|weekly|monthly|quarterly|yearly)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    markers = [
        "fasting_glucose",
        "hba1c",
        "triglycerides",
        "hdl_cholesterol",
        "ldl_cholesterol",
        "apob",
        "hs_crp",
        "egfr",
        "alt",
        "ast",
        "ggt",
    ]
    rows = (
        db.query(LaboratoryResult)
        .filter(
            LaboratoryResult.user_id == current_user.id,
            LaboratoryResult.is_deleted.is_(False),
            LaboratoryResult.marker_code.in_(markers),
        )
        .order_by(LaboratoryResult.collected_at.asc())
        .all()
    )
    series = {}
    for m in markers:
        recs = [
            {"observed_at": r.collected_at, "value": r.value, "unit": r.unit, "source_category": r.source_category}
            for r in rows
            if r.marker_code == m
        ]
        if recs:
            series[m] = build_longitudinal_series(recs, granularity=granularity)
    return {"series": series, "annotations": _events_for_user(db, current_user.id)}


@router.get("/cardiovascular")
def progress_cardiovascular(
    granularity: str = Query(default="daily", pattern="^(daily|weekly|monthly|quarterly|yearly)$"),
    smoothing: int | None = Query(default=None, ge=2, le=30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    types = ["systolic_bp", "diastolic_bp", "resting_heart_rate", "vo2max"]
    rows = (
        db.query(Measurement)
        .filter(
            Measurement.user_id == current_user.id,
            Measurement.is_deleted.is_(False),
            Measurement.measurement_type.in_(types),
        )
        .order_by(Measurement.measured_at.asc())
        .all()
    )
    series = {}
    for t in types:
        recs = [
            {"observed_at": r.measured_at, "value": r.value, "unit": r.unit, "source_category": r.source_category}
            for r in rows
            if r.measurement_type == t
        ]
        series[t] = build_longitudinal_series(recs, granularity=granularity, smoothing_window=smoothing)
    return {"series": series, "annotations": _events_for_user(db, current_user.id)}


@router.get("/summary")
def progress_summary(
    date_a: datetime | None = Query(default=None),
    date_b: datetime | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Compare physiological snapshots between any two dates (or earliest vs latest)."""
    meas = (
        db.query(Measurement)
        .filter(Measurement.user_id == current_user.id, Measurement.is_deleted.is_(False))
        .order_by(Measurement.measured_at.asc())
        .all()
    )
    labs = (
        db.query(LaboratoryResult)
        .filter(LaboratoryResult.user_id == current_user.id, LaboratoryResult.is_deleted.is_(False))
        .order_by(LaboratoryResult.collected_at.asc())
        .all()
    )

    def _closest(items: list, dt_attr: str, target: datetime | None, pick_last: bool):
        if not items:
            return None
        if target is None:
            return items[-1] if pick_last else items[0]
        return min(items, key=lambda x: abs((getattr(x, dt_attr) - target).total_seconds()))

    comparisons: list[dict] = []
    by_mtype: dict[str, list] = {}
    for m in meas:
        by_mtype.setdefault(m.measurement_type, []).append(m)
    for mtype, lst in by_mtype.items():
        if len(lst) < 1:
            continue
        a = _closest(lst, "measured_at", date_a, False)
        b = _closest(lst, "measured_at", date_b, True)
        delta = round(b.value - a.value, 3) if (a and b and a.unit == b.unit) else None
        comparisons.append(
            {
                "domain": "measurement",
                "metric": mtype,
                "from_date": a.measured_at.isoformat() if a else None,
                "from_value": a.value if a else None,
                "to_date": b.measured_at.isoformat() if b else None,
                "to_value": b.value if b else None,
                "unit": b.unit if b else None,
                "delta": delta,
            }
        )

    by_lab: dict[str, list] = {}
    for l in labs:
        by_lab.setdefault(l.marker_code, []).append(l)
    for code, lst in by_lab.items():
        a = _closest(lst, "collected_at", date_a, False)
        b = _closest(lst, "collected_at", date_b, True)
        delta = round(b.value - a.value, 3) if (a and b and a.unit == b.unit) else None
        comparisons.append(
            {
                "domain": "lab",
                "metric": code,
                "from_date": a.collected_at.isoformat() if a else None,
                "from_value": a.value if a else None,
                "to_date": b.collected_at.isoformat() if b else None,
                "to_value": b.value if b else None,
                "unit": b.unit if b else None,
                "delta": delta,
            }
        )

    return {
        "total_measurements": len(meas),
        "total_labs": len(labs),
        "comparisons": comparisons,
        "annotations": _events_for_user(db, current_user.id),
    }
