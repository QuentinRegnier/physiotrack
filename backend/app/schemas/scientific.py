"""Pydantic schemas for alerts, assessments, optimization, imports, and pagination."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AlertAcknowledgeRequest(BaseModel):
    note: str | None = Field(default=None, max_length=500)


class AlertResolveRequest(BaseModel):
    reason: str = Field(min_length=2, max_length=500)


class AlertTransitionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    from_state: str
    to_state: str
    transitioned_at: datetime
    reason: str
    trigger_data: dict[str, Any]
    data_quality_note: str | None


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rule_id: str
    alert_key: str
    alert_type: str
    state: str
    severity: str
    is_active: bool
    title_en: str
    title_fr: str
    message_en: str
    message_fr: str
    explanation_en: str
    explanation_fr: str
    triggered_variables: dict[str, Any]
    thresholds_used: dict[str, Any]
    scientific_reference: str
    classification_type: str
    first_detected_at: datetime
    last_confirmed_at: datetime
    confirmation_count: int
    acknowledged_at: datetime | None
    acknowledged_note: str | None
    resolved_at: datetime | None
    resolution_reason: str | None


class AssessmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    assessed_at: datetime
    overall_status: str
    overall_confidence: str
    indicator_snapshot: dict[str, Any]
    individual_findings: list[dict[str, Any]]
    combined_findings: list[dict[str, Any]]
    data_quality_report: dict[str, Any]
    missing_priority_data: list[dict[str, Any]]


class OptimizationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    computed_at: datetime
    status: str
    confidence_level: str
    summary_message_en: str
    summary_message_fr: str
    current_state_vector: dict[str, Any]
    weight_range: dict[str, Any] | None
    body_composition_targets: dict[str, Any] | None
    pareto_frontier: list[dict[str, Any]]
    forbes_projection: dict[str, Any] | None
    uncertainty_analysis: dict[str, Any]
    missing_inputs: list[str]
    limitations: list[str]


class ImportPreviewRequest(BaseModel):
    format_type: str = Field(pattern="^(csv|json|renpho_csv)$")
    content: str = Field(min_length=1)


class ImportCommitRequest(BaseModel):
    format_type: str = Field(pattern="^(csv|json|renpho_csv)$")
    filename: str | None = None
    measurements: list[dict[str, Any]] = Field(default_factory=list)
    body_composition: list[dict[str, Any]] = Field(default_factory=list)
    labs: list[dict[str, Any]] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
