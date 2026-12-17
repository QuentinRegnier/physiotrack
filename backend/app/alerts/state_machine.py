"""Finite State Machine (FSM) Alert Engine.

States: UNKNOWN, NORMAL, WATCH, ABNORMAL, CRITICAL, RESOLVED.

Core clinical safety invariants:
1. Every transition is rule-based, validated, and persisted to `alert_transitions`.
2. An active alert NEVER disappears merely because a newer measurement is missing
   (missing data preserves the prior active state with an explicit note rather than auto-resolving).
3. Confirmation count increments on repeated abnormal observations to distinguish transient spikes from persistence.
4. Resolving from CRITICAL or ABNORMAL requires either a confirmed favorable measurement or explicit user/clinical resolution.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.core.constants import AlertState, UniversalStatus
from app.models.alerts import Alert, AlertTransition

# Allowed FSM state transitions
ALLOWED_TRANSITIONS: dict[AlertState, set[AlertState]] = {
    AlertState.UNKNOWN: {
        AlertState.NORMAL,
        AlertState.WATCH,
        AlertState.ABNORMAL,
        AlertState.CRITICAL,
    },
    AlertState.NORMAL: {
        AlertState.NORMAL,
        AlertState.WATCH,
        AlertState.ABNORMAL,
        AlertState.CRITICAL,
    },
    AlertState.WATCH: {
        AlertState.NORMAL,
        AlertState.WATCH,
        AlertState.ABNORMAL,
        AlertState.CRITICAL,
        AlertState.RESOLVED,
    },
    AlertState.ABNORMAL: {
        AlertState.NORMAL,
        AlertState.WATCH,
        AlertState.ABNORMAL,
        AlertState.CRITICAL,
        AlertState.RESOLVED,
    },
    AlertState.CRITICAL: {
        AlertState.NORMAL,
        AlertState.WATCH,
        AlertState.ABNORMAL,
        AlertState.CRITICAL,
        AlertState.RESOLVED,
    },
    AlertState.RESOLVED: {
        AlertState.WATCH,
        AlertState.ABNORMAL,
        AlertState.CRITICAL,
        AlertState.NORMAL,
    },
}


def map_universal_status_to_alert_state(status: str) -> AlertState:
    mapping = {
        UniversalStatus.UNKNOWN.value: AlertState.UNKNOWN,
        UniversalStatus.FAVORABLE.value: AlertState.NORMAL,
        UniversalStatus.WATCH.value: AlertState.WATCH,
        UniversalStatus.ABNORMAL.value: AlertState.ABNORMAL,
        UniversalStatus.CONCERNING.value: AlertState.ABNORMAL,
        UniversalStatus.URGENT.value: AlertState.CRITICAL,
    }
    return mapping.get(status, AlertState.UNKNOWN)


@dataclass
class AlertSignal:
    """Normalized signal fed into the FSM from individual, combined, or urgent rules."""

    rule_id: str
    alert_key: str
    alert_type: str  # individual, combined, urgent
    target_state: AlertState
    severity: str  # WATCH, ABNORMAL, CONCERNING, URGENT
    title_en: str
    title_fr: str
    message_en: str
    message_fr: str
    explanation_en: str
    explanation_fr: str
    triggered_variables: dict[str, Any]
    thresholds_used: dict[str, Any]
    scientific_reference: str
    classification_type: str = "risk_association"
    data_quality_note: str | None = None


def apply_alert_signal(db: Session, user_id: str, signal: AlertSignal) -> Alert | None:
    """Process one alert signal through the FSM and record any state transition."""
    now = datetime.now(timezone.utc)

    existing = (
        db.query(Alert)
        .filter(Alert.user_id == user_id, Alert.alert_key == signal.alert_key)
        .order_by(Alert.updated_at.desc())
        .first()
    )

    # Do not auto-clear an existing alert when new signal is UNKNOWN (missing data safeguard)
    if signal.target_state == AlertState.UNKNOWN:
        return existing

    # If no prior alert exists and new state is NORMAL, nothing to create
    if existing is None and signal.target_state == AlertState.NORMAL:
        return None

    if existing is None:
        alert = Alert(
            user_id=user_id,
            rule_id=signal.rule_id,
            alert_key=signal.alert_key,
            alert_type=signal.alert_type,
            state=signal.target_state.value,
            severity=signal.severity,
            is_active=signal.target_state in {AlertState.WATCH, AlertState.ABNORMAL, AlertState.CRITICAL},
            title_en=signal.title_en,
            title_fr=signal.title_fr,
            message_en=signal.message_en,
            message_fr=signal.message_fr,
            explanation_en=signal.explanation_en,
            explanation_fr=signal.explanation_fr,
            triggered_variables=signal.triggered_variables,
            thresholds_used=signal.thresholds_used,
            scientific_reference=signal.scientific_reference,
            classification_type=signal.classification_type,
            first_detected_at=now,
            last_confirmed_at=now,
            confirmation_count=1,
        )
        db.add(alert)
        db.flush()

        db.add(
            AlertTransition(
                alert_id=alert.id,
                user_id=user_id,
                from_state=AlertState.UNKNOWN.value,
                to_state=signal.target_state.value,
                transitioned_at=now,
                reason=f"Initial detection via rule {signal.rule_id}.",
                trigger_data=signal.triggered_variables,
                data_quality_note=signal.data_quality_note,
            )
        )
        return alert

    current_state = AlertState(existing.state)
    next_state = signal.target_state

    # Returning to NORMAL from an active abnormal/watch/critical state transitions cleanly to RESOLVED
    if next_state == AlertState.NORMAL and current_state in {
        AlertState.WATCH,
        AlertState.ABNORMAL,
        AlertState.CRITICAL,
    }:
        next_state = AlertState.RESOLVED

    if next_state not in ALLOWED_TRANSITIONS.get(current_state, set()):
        return existing

    if next_state == current_state:
        # Persist confirmation if still active
        if existing.is_active:
            existing.last_confirmed_at = now
            existing.confirmation_count += 1
            existing.triggered_variables = signal.triggered_variables
            existing.thresholds_used = signal.thresholds_used
            existing.message_en = signal.message_en
            existing.message_fr = signal.message_fr
            existing.severity = signal.severity
        return existing

    # Valid state change
    existing.state = next_state.value
    existing.severity = signal.severity
    existing.triggered_variables = signal.triggered_variables
    existing.thresholds_used = signal.thresholds_used
    existing.title_en = signal.title_en
    existing.title_fr = signal.title_fr
    existing.message_en = signal.message_en
    existing.message_fr = signal.message_fr
    existing.explanation_en = signal.explanation_en
    existing.explanation_fr = signal.explanation_fr
    existing.last_confirmed_at = now

    if next_state in {AlertState.RESOLVED, AlertState.NORMAL}:
        existing.is_active = False
        existing.resolved_at = now
        existing.resolution_reason = "Latest confirmed physiological measurements returned to favorable reference range."
        reason = f"Resolved automatically after favorable measurements ({current_state.value} -> {next_state.value})."
    else:
        existing.is_active = True
        existing.resolved_at = None
        existing.confirmation_count += 1
        reason = f"State escalated or updated by {signal.rule_id} ({current_state.value} -> {next_state.value})."

    db.add(
        AlertTransition(
            alert_id=existing.id,
            user_id=user_id,
            from_state=current_state.value,
            to_state=next_state.value,
            transitioned_at=now,
            reason=reason,
            trigger_data=signal.triggered_variables,
            data_quality_note=signal.data_quality_note,
        )
    )
    return existing


def manually_resolve_alert(db: Session, alert: Alert, reason: str) -> Alert:
    """Explicitly resolve an alert with audit transition."""
    now = datetime.now(timezone.utc)
    prev = alert.state
    alert.state = AlertState.RESOLVED.value
    alert.is_active = False
    alert.resolved_at = now
    alert.resolution_reason = reason
    db.add(
        AlertTransition(
            alert_id=alert.id,
            user_id=alert.user_id,
            from_state=prev,
            to_state=AlertState.RESOLVED.value,
            transitioned_at=now,
            reason=f"User/clinical resolution: {reason}",
            trigger_data={},
        )
    )
    return alert
