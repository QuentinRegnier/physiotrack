"""Body composition scientific indicator modules."""

from app.scientific.body_composition.fmi_ffmi import FFMIIndicator, FMIIndicator
from app.scientific.body_composition.smi_almi import (
    ALMIIndicator,
    SMIHeightIndicator,
    SMIPercentIndicator,
)

BODY_COMPOSITION_INDICATORS = [
    FMIIndicator(),
    FFMIIndicator(),
    SMIHeightIndicator(),
    SMIPercentIndicator(),
    ALMIIndicator(),
]
