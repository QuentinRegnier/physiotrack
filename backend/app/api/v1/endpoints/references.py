"""Scientific Reference Database endpoints."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, HTTPException, Query, status

from app.references.registry import REFERENCES_BY_ID, SCIENTIFIC_REFERENCES

router = APIRouter(prefix="/references", tags=["Scientific References"])


def _serialize_ref(ref) -> dict:
    d = asdict(ref)
    d["reference_type"] = ref.reference_type.value
    d["last_verification_date"] = ref.last_verification_date.isoformat()
    d["thresholds"] = [
        {
            **asdict(b),
            "reference_category": b.reference_category.value,
            "assigned_status": b.assigned_status.value,
        }
        for b in ref.thresholds
    ]
    return d


@router.get("")
def list_references(
    search: str | None = Query(default=None),
    category: str | None = Query(default=None),
):
    """List verified scientific publications, clinical guidelines, and indicator-specific thresholds."""
    items = SCIENTIFIC_REFERENCES
    if category:
        items = [r for r in items if r.reference_type.value == category]
    if search:
        q = search.strip().lower()
        items = [
            r
            for r in items
            if q in r.publication_title.lower()
            or q in r.source_organization.lower()
            or q in r.authors.lower()
            or q in r.indicator_id.lower()
        ]
    return [_serialize_ref(r) for r in items]


@router.get("/indicator/{indicator_id}")
def get_references_for_indicator(indicator_id: str):
    matched = [
        _serialize_ref(r)
        for r in SCIENTIFIC_REFERENCES
        if r.indicator_id == indicator_id or any(b.indicator_id == indicator_id for b in r.thresholds)
    ]
    return {"indicator_id": indicator_id, "references": matched}


@router.get("/{reference_id}")
def get_reference(reference_id: str):
    ref = REFERENCES_BY_ID.get(reference_id)
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scientific reference not found")
    return _serialize_ref(ref)
