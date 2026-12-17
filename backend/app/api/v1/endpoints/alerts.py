"""FSM Alert Management endpoints preserving full state transition history."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.alerts.state_machine import manually_resolve_alert
from app.database.session import get_db
from app.models.alerts import Alert, AlertTransition
from app.models.user import User
from app.schemas.scientific import (
    AlertAcknowledgeRequest,
    AlertOut,
    AlertResolveRequest,
    AlertTransitionOut,
)
from app.security.dependencies import get_current_user, record_audit_log

router = APIRouter(prefix="/alerts", tags=["Alerts (FSM)"])


@router.get("", response_model=list[AlertOut])
def list_alerts(
    alert_type: str | None = Query(default=None),
    state: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Alert).filter(Alert.user_id == current_user.id)
    if alert_type:
        q = q.filter(Alert.alert_type == alert_type)
    if state:
        q = q.filter(Alert.state == state)
    return q.order_by(Alert.is_active.desc(), Alert.last_confirmed_at.desc()).all()


@router.get("/active", response_model=list[AlertOut])
def list_active_alerts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Alert)
        .filter(Alert.user_id == current_user.id, Alert.is_active.is_(True))
        .order_by(Alert.last_confirmed_at.desc())
        .all()
    )


@router.get("/history", response_model=list[AlertTransitionOut])
def list_alert_transitions_history(
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(AlertTransition)
        .filter(AlertTransition.user_id == current_user.id)
        .order_by(AlertTransition.transitioned_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/{alert_id}")
def get_alert_detail(
    alert_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.user_id == current_user.id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    transitions = (
        db.query(AlertTransition)
        .filter(AlertTransition.alert_id == alert.id)
        .order_by(AlertTransition.transitioned_at.desc())
        .all()
    )
    return {
        "alert": AlertOut.model_validate(alert).model_dump(),
        "transitions": [AlertTransitionOut.model_validate(tr).model_dump() for tr in transitions],
    }


@router.post("/{alert_id}/acknowledge", response_model=AlertOut)
def acknowledge_alert(
    alert_id: str,
    payload: AlertAcknowledgeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.user_id == current_user.id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert.acknowledged_at = datetime.now(timezone.utc)
    alert.acknowledged_note = payload.note
    record_audit_log(db, user_id=current_user.id, action="alert_acknowledged", resource_type="alert", resource_id=alert.id)
    db.commit()
    db.refresh(alert)
    return alert


@router.post("/{alert_id}/resolve", response_model=AlertOut)
def resolve_alert(
    alert_id: str,
    payload: AlertResolveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.user_id == current_user.id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    manually_resolve_alert(db, alert, payload.reason)
    record_audit_log(db, user_id=current_user.id, action="alert_resolved", resource_type="alert", resource_id=alert.id)
    db.commit()
    db.refresh(alert)
    return alert
