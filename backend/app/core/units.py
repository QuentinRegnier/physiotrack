"""Validated clinical and SI unit conversion engine.

Raw submitted values and units are always preserved in the database.
All unit normalization happens explicitly here inside the calculation engine.
Unknown or incompatible units raise UnitConversionError rather than silently guessing.
"""

from __future__ import annotations


class UnitConversionError(ValueError):
    """Raised when a unit is unsupported or incompatible with a quantity."""


def _norm(unit: str) -> str:
    return unit.strip().lower().replace(" ", "").replace("μ", "u").replace("µ", "u")


def convert_mass_to_kg(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"kg", "kilogram", "kilograms"}:
        return float(value)
    if u in {"lb", "lbs", "pound", "pounds"}:
        return float(value) * 0.45359237
    if u in {"g", "gram", "grams"}:
        return float(value) / 1000.0
    raise UnitConversionError(f"Unsupported mass unit: '{unit}'")


def convert_length_to_cm(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"cm", "centimeter", "centimeters"}:
        return float(value)
    if u in {"m", "meter", "meters"}:
        return float(value) * 100.0
    if u in {"mm", "millimeter", "millimeters"}:
        return float(value) / 10.0
    if u in {"in", "inch", "inches"}:
        return float(value) * 2.54
    if u in {"ft", "foot", "feet"}:
        return float(value) * 30.48
    raise UnitConversionError(f"Unsupported length unit: '{unit}'")


def convert_length_to_m(value: float, unit: str) -> float:
    return convert_length_to_cm(value, unit) / 100.0


def convert_glucose_to_mmol_l(value: float, unit: str) -> float:
    """Convert blood glucose to mmol/L (MW glucose = 180.156 g/mol -> factor 18.0182)."""
    u = _norm(unit)
    if u in {"mmol/l", "mmoll"}:
        return float(value)
    if u in {"mg/dl", "mgdl"}:
        return float(value) / 18.0182
    if u in {"g/l", "gl"}:
        return (float(value) * 100.0) / 18.0182
    raise UnitConversionError(f"Unsupported glucose unit: '{unit}'")


def convert_glucose_to_mg_dl(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"mg/dl", "mgdl"}:
        return float(value)
    if u in {"mmol/l", "mmoll"}:
        return float(value) * 18.0182
    if u in {"g/l", "gl"}:
        return float(value) * 100.0
    raise UnitConversionError(f"Unsupported glucose unit: '{unit}'")


def convert_insulin_to_uu_ml(value: float, unit: str) -> float:
    """Convert insulin to µU/mL (mU/L). Conversion: 1 µU/mL = 6.945 pmol/L (WHO 1st IRP)."""
    u = _norm(unit)
    if u in {"uu/ml", "uiu/ml", "mu/l", "miu/l"}:
        return float(value)
    if u in {"pmol/l", "pmoll"}:
        return float(value) / 6.945
    raise UnitConversionError(f"Unsupported insulin unit: '{unit}'")


def convert_cholesterol_to_mmol_l(value: float, unit: str) -> float:
    """Convert cholesterol (TC, LDL, HDL, Non-HDL) to mmol/L (factor 38.67)."""
    u = _norm(unit)
    if u in {"mmol/l", "mmoll"}:
        return float(value)
    if u in {"mg/dl", "mgdl"}:
        return float(value) / 38.67
    if u in {"g/l", "gl"}:
        return (float(value) * 100.0) / 38.67
    raise UnitConversionError(f"Unsupported cholesterol unit: '{unit}'")


def convert_cholesterol_to_mg_dl(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"mg/dl", "mgdl"}:
        return float(value)
    if u in {"mmol/l", "mmoll"}:
        return float(value) * 38.67
    if u in {"g/l", "gl"}:
        return float(value) * 100.0
    raise UnitConversionError(f"Unsupported cholesterol unit: '{unit}'")


def convert_triglycerides_to_mmol_l(value: float, unit: str) -> float:
    """Convert triglycerides to mmol/L (factor 88.57)."""
    u = _norm(unit)
    if u in {"mmol/l", "mmoll"}:
        return float(value)
    if u in {"mg/dl", "mgdl"}:
        return float(value) / 88.57
    if u in {"g/l", "gl"}:
        return (float(value) * 100.0) / 88.57
    raise UnitConversionError(f"Unsupported triglycerides unit: '{unit}'")


def convert_triglycerides_to_mg_dl(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"mg/dl", "mgdl"}:
        return float(value)
    if u in {"mmol/l", "mmoll"}:
        return float(value) * 88.57
    if u in {"g/l", "gl"}:
        return float(value) * 100.0
    raise UnitConversionError(f"Unsupported triglycerides unit: '{unit}'")


def convert_hba1c_to_percent(value: float, unit: str) -> float:
    """Convert HbA1c between NGSP (%) and IFCC (mmol/mol).

    Master equation (Hoelzel et al. 2004): NGSP(%) = 0.09148 * IFCC(mmol/mol) + 2.152
    """
    u = _norm(unit)
    if u in {"%", "percent", "ngsp"}:
        return float(value)
    if u in {"mmol/mol", "ifcc"}:
        return 0.09148 * float(value) + 2.152
    raise UnitConversionError(f"Unsupported HbA1c unit: '{unit}'")


def convert_bp_to_mmhg(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"mmhg"}:
        return float(value)
    if u in {"kpa"}:
        return float(value) * 7.50062
    raise UnitConversionError(f"Unsupported blood pressure unit: '{unit}'")


def convert_crp_to_mg_l(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"mg/l", "mgl"}:
        return float(value)
    if u in {"mg/dl", "mgdl"}:
        return float(value) * 10.0
    raise UnitConversionError(f"Unsupported CRP unit: '{unit}'")


def convert_creatinine_to_umol_l(value: float, unit: str) -> float:
    u = _norm(unit)
    if u in {"umol/l", "umoll"}:
        return float(value)
    if u in {"mg/dl", "mgdl"}:
        return float(value) * 88.42
    raise UnitConversionError(f"Unsupported creatinine unit: '{unit}'")
