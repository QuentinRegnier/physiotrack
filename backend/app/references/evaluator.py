"""Universal visual status evaluator backed strictly by indicator-specific scientific references."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.constants import UniversalStatus
from app.references.registry import REFERENCES_BY_ID, ThresholdBand, get_thresholds_for_indicator


@dataclass
class EvaluationOutcome:
    status: UniversalStatus
    label_en: str
    label_fr: str
    matched_band: ThresholdBand | None
    reference_id: str | None
    reference_citation: str | None
    reference_category: str | None
    has_validated_threshold: bool


def evaluate_indicator_value(
    indicator_id: str,
    value: float | None,
    *,
    sex: str = "not_provided",
    age_years: float | None = None,
) -> EvaluationOutcome:
    """Assign a universal display status using ONLY documented indicator-specific thresholds.

    If no validated threshold exists for the indicator (or sex/age cohort), explicitly returns:
    'Insufficient evidence to assign a reliable clinical status.'
    """
    if value is None:
        return EvaluationOutcome(
            status=UniversalStatus.UNKNOWN,
            label_en="No usable data",
            label_fr="Aucune donnée exploitable",
            matched_band=None,
            reference_id=None,
            reference_citation=None,
            reference_category=None,
            has_validated_threshold=False,
        )

    bands = get_thresholds_for_indicator(indicator_id, sex=sex, age_years=age_years)
    if not bands:
        return EvaluationOutcome(
            status=UniversalStatus.UNKNOWN,
            label_en="Insufficient evidence to assign a reliable clinical status.",
            label_fr="Données scientifiques insuffisantes pour attribuer un statut clinique fiable.",
            matched_band=None,
            reference_id=None,
            reference_citation=None,
            reference_category=None,
            has_validated_threshold=False,
        )

    for band in bands:
        lower_ok = band.lower_bound is None or value >= band.lower_bound
        if band.upper_bound is None:
            upper_ok = True
        elif band.upper_inclusive:
            upper_ok = value <= band.upper_bound
        else:
            upper_ok = value < band.upper_bound

        if lower_ok and upper_ok:
            ref = REFERENCES_BY_ID.get(band.reference_id)
            citation = (
                f"{ref.source_organization} ({ref.publication_year}): {ref.publication_title}"
                if ref
                else None
            )
            return EvaluationOutcome(
                status=band.assigned_status,
                label_en=band.label_en,
                label_fr=band.label_fr,
                matched_band=band,
                reference_id=band.reference_id,
                reference_citation=citation,
                reference_category=band.reference_category.value,
                has_validated_threshold=True,
            )

    return EvaluationOutcome(
        status=UniversalStatus.UNKNOWN,
        label_en="Insufficient evidence to assign a reliable clinical status.",
        label_fr="Données scientifiques insuffisantes pour attribuer un statut clinique fiable.",
        matched_band=None,
        reference_id=None,
        reference_citation=None,
        reference_category=None,
        has_validated_threshold=False,
    )


def serialize_threshold_bands(
    indicator_id: str,
    *,
    sex: str = "not_provided",
    age_years: float | None = None,
) -> list[dict]:
    """Return ordered, sex/age-filtered reference bands for UI range visualization."""
    bands = get_thresholds_for_indicator(indicator_id, sex=sex, age_years=age_years)
    ordered = sorted(
        bands,
        key=lambda b: (
            float("-inf") if b.lower_bound is None else b.lower_bound,
            float("inf") if b.upper_bound is None else b.upper_bound,
        ),
    )
    return [
        {
            "lower_bound": b.lower_bound,
            "upper_bound": b.upper_bound,
            "upper_inclusive": b.upper_inclusive,
            "status": b.assigned_status.value,
            "label_en": b.label_en,
            "label_fr": b.label_fr,
            "unit": b.unit,
            "reference_category": b.reference_category.value,
        }
        for b in ordered
    ]
