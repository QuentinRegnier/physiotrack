"""Metabolic scientific indicator modules."""

from app.scientific.metabolic.glycemic import HOMAIRIndicator, QUICKIIndicator, TyGIndicator
from app.scientific.metabolic.lipids import (
    LDLHDLRatioIndicator,
    NonHDLIndicator,
    TCHDLRatioIndicator,
    TGHDLRatioIndicator,
)
from app.scientific.metabolic.visceral import LAPIndicator, VAIIndicator

METABOLIC_INDICATORS = [
    LAPIndicator(),
    VAIIndicator(),
    HOMAIRIndicator(),
    QUICKIIndicator(),
    TyGIndicator(),
    NonHDLIndicator(),
    TGHDLRatioIndicator(),
    TCHDLRatioIndicator(),
    LDLHDLRatioIndicator(),
]
