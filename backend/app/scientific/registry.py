"""Central registry of all independent scientific indicator modules."""

from __future__ import annotations

from app.scientific.anthropometry import ANTHROPOMETRY_INDICATORS
from app.scientific.base import (
    BaseIndicator,
    CalculationContext,
    IndicatorCalculationOutput,
    IndicatorMetadata,
)
from app.scientific.body_composition import BODY_COMPOSITION_INDICATORS
from app.scientific.cardiovascular import CARDIOVASCULAR_INDICATORS
from app.scientific.metabolic import METABOLIC_INDICATORS

ALL_INDICATORS: list[BaseIndicator] = [
    *ANTHROPOMETRY_INDICATORS,
    *BODY_COMPOSITION_INDICATORS,
    *METABOLIC_INDICATORS,
    *CARDIOVASCULAR_INDICATORS,
]

INDICATORS_BY_ID: dict[str, BaseIndicator] = {ind.metadata.id: ind for ind in ALL_INDICATORS}


def list_indicator_metadata() -> list[IndicatorMetadata]:
    return [ind.metadata for ind in ALL_INDICATORS]


def get_indicator(indicator_id: str) -> BaseIndicator | None:
    return INDICATORS_BY_ID.get(indicator_id)


def calculate_all_indicators(ctx: CalculationContext) -> dict[str, IndicatorCalculationOutput]:
    """Run every registered scientific indicator safely against the provided context."""
    results: dict[str, IndicatorCalculationOutput] = {}
    for ind in ALL_INDICATORS:
        results[ind.metadata.id] = ind.calculate(ctx)
    return results
