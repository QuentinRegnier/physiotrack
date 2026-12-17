"""Anthropometric scientific indicator modules."""

from app.scientific.anthropometry.absi import ABSIIndicator
from app.scientific.anthropometry.avi import AVIIndicator
from app.scientific.anthropometry.bai import BAIIndicator
from app.scientific.anthropometry.bmi import BMIIndicator
from app.scientific.anthropometry.bri import BRIIndicator
from app.scientific.anthropometry.conicity import ConicityIndexIndicator
from app.scientific.anthropometry.rfm import RFMIndicator
from app.scientific.anthropometry.whr import WHRIndicator
from app.scientific.anthropometry.whtr import WHtRIndicator
from app.scientific.anthropometry.wwi import WWIIndicator

ANTHROPOMETRY_INDICATORS = [
    BMIIndicator(),
    WHtRIndicator(),
    WHRIndicator(),
    ABSIIndicator(),
    BRIIndicator(),
    BAIIndicator(),
    RFMIndicator(),
    ConicityIndexIndicator(),
    AVIIndicator(),
    WWIIndicator(),
]
