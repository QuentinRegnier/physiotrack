"""Scientific indicator catalog, on-demand calculation, latest results, and history endpoints."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.scientific import IndicatorResult
from app.models.user import User
from app.references.evaluator import evaluate_indicator_value, serialize_threshold_bands
from app.scientific.registry import calculate_all_indicators, get_indicator, list_indicator_metadata
from app.security.dependencies import get_current_user
from app.services.assessment_service import build_user_calculation_context

router = APIRouter(prefix="/indicators", tags=["Scientific Indicators"])


@router.get("")
def list_indicators():
    """Return full documented catalog of all scientific indicators and formulas."""
    return [asdict(m) for m in list_indicator_metadata()]


@router.post("/calculate")
def calculate_indicators_now(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Calculate all scientific indicators live from the user's latest observations."""
    ctx, _, _ = build_user_calculation_context(db, current_user.id)
    results = calculate_all_indicators(ctx)
    payload = []
    for ind_id, out in results.items():
        ev = evaluate_indicator_value(ind_id, out.value, sex=ctx.biological_sex, age_years=ctx.age_years)
        bands = serialize_threshold_bands(ind_id, sex=ctx.biological_sex, age_years=ctx.age_years)
        payload.append(
            {
                "indicator_id": ind_id,
                "metadata": asdict(out.metadata),
                "value": out.value,
                "unit": out.unit,
                "calculable": out.calculable,
                "status": ev.status.value,
                "status_label_en": ev.label_en,
                "status_label_fr": ev.label_fr,
                "has_validated_threshold": ev.has_validated_threshold,
                "reference_category": ev.reference_category,
                "reference_citation": ev.reference_citation,
                "reference_bands": bands,
                "confidence": out.confidence,
                "inputs_used": out.inputs_used,
                "missing_inputs": out.missing_inputs,
                "warnings": out.warnings,
                "explanation_en": out.explanation_en,
                "explanation_fr": out.explanation_fr,
                "observation_date": out.observation_date.isoformat() if out.observation_date else None,
            }
        )
    return {"count": len(payload), "calculable_count": sum(1 for p in payload if p["calculable"]), "results": payload}


@router.get("/results")
def get_latest_indicator_results(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Compute and return latest scientific indicators with full transparency."""
    return calculate_indicators_now(current_user=current_user, db=db)


@router.get("/history")
def get_indicator_history(
    indicator_id: str | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(IndicatorResult).filter(IndicatorResult.user_id == current_user.id)
    if indicator_id:
        q = q.filter(IndicatorResult.indicator_id == indicator_id)
    rows = q.order_by(IndicatorResult.calculated_at.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "indicator_id": r.indicator_id,
            "calculated_at": r.calculated_at.isoformat(),
            "observation_date": r.observation_date.isoformat() if r.observation_date else None,
            "value": r.value,
            "unit": r.unit,
            "status": r.status,
            "confidence": r.confidence,
            "calculation_version": r.calculation_version,
            "inputs_used": r.inputs_used,
            "warnings": r.warnings,
        }
        for r in rows
    ]


@router.get("/{indicator_id}")
def get_indicator_definition(indicator_id: str):
    ind = get_indicator(indicator_id)
    if not ind:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    return asdict(ind.metadata)
