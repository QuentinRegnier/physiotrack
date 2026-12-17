"""Cardiovascular scientific indicator modules."""

from app.scientific.cardiovascular.hemodynamics import (
    ApproximateMAPIndicator,
    PulsePressureIndicator,
)
from app.scientific.cardiovascular.risk_models import SCORE2Indicator, SCORE2OPIndicator

CARDIOVASCULAR_INDICATORS = [
    PulsePressureIndicator(),
    ApproximateMAPIndicator(),
    SCORE2Indicator(),
    SCORE2OPIndicator(),
]
