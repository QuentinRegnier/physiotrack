"""Export all ORM models so Alembic and SQLAlchemy metadata register every table."""

from app.models.alerts import Alert, AlertRule, AlertTransition
from app.models.clinical import ClinicalRecord, MedicalEvent, Medication
from app.models.labs import LaboratoryResult
from app.models.measurements import BodyCompositionMeasurement, Measurement
from app.models.scientific import (
    IndicatorDefinition,
    IndicatorResult,
    ReferenceThreshold,
    ScientificReference,
)
from app.models.system import Assessment, AuditLog, ImportJob, OptimizationResult
from app.models.user import User, UserProfile, UserProfileHistory, UserSettings

__all__ = [
    "User",
    "UserProfile",
    "UserProfileHistory",
    "UserSettings",
    "Measurement",
    "BodyCompositionMeasurement",
    "LaboratoryResult",
    "ClinicalRecord",
    "Medication",
    "MedicalEvent",
    "IndicatorDefinition",
    "IndicatorResult",
    "ScientificReference",
    "ReferenceThreshold",
    "AlertRule",
    "Alert",
    "AlertTransition",
    "Assessment",
    "OptimizationResult",
    "ImportJob",
    "AuditLog",
]
