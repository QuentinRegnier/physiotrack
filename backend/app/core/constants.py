"""Domain enums and canonical vocabularies for PhysioTrack."""

from enum import StrEnum


class SourceCategory(StrEnum):
    """Mandatory data provenance classification."""

    PERSONAL = "PERSONAL"
    MEDICAL = "MEDICAL"
    DEVICE = "DEVICE"
    IMPORTED = "IMPORTED"
    CALCULATED = "CALCULATED"
    ESTIMATED = "ESTIMATED"


class BiologicalSex(StrEnum):
    """Biological sex input used strictly by sex-specific physiological equations."""

    NOT_PROVIDED = "not_provided"
    FEMALE = "female"
    MALE = "male"
    INTERSEX = "intersex"
    UNKNOWN = "unknown"


class SmokingStatus(StrEnum):
    NOT_PROVIDED = "not_provided"
    NEVER = "never"
    CURRENT = "current"
    FORMER = "former"
    UNKNOWN = "unknown"


class DiscreteClinicalStatus(StrEnum):
    """Explicit discrete status preventing forced binary assumptions."""

    NOT_PROVIDED = "not_provided"
    NO = "no"
    YES = "yes"
    UNKNOWN = "unknown"


class DiagnosisStatus(StrEnum):
    NOT_PROVIDED = "not_provided"
    NO_DIAGNOSIS_KNOWN = "no_diagnosis_known"
    DIAGNOSED = "diagnosed"
    UNDER_INVESTIGATION = "under_investigation"
    UNKNOWN = "unknown"


class FastingStatus(StrEnum):
    NOT_PROVIDED = "not_provided"
    YES = "yes"
    NO = "no"
    UNKNOWN = "unknown"


class BodyCompMethod(StrEnum):
    """Measurement methodology for body composition (explicitly separates BIA from DXA/MRI)."""

    RENPHO_MORPHOSCAN_BASE = "renpho_morphoscan_base"
    BIA_OTHER = "bia_other"
    DXA = "dxa"
    MRI = "mri"
    CT = "ct"
    ADP = "air_displacement_plethysmography"
    SKINFOLD = "skinfold"
    ULTRASOUND = "ultrasound"
    UNKNOWN = "unknown"


class MeasurementOriginKind(StrEnum):
    """Distinguishes direct measurements from device estimates and formulas."""

    DIRECT_MEASUREMENT = "direct_measurement"
    DEVICE_ESTIMATE = "device_estimate"
    FORMULA_DERIVED = "formula_derived"
    CLINICALLY_MEASURED = "clinically_measured"


class UniversalStatus(StrEnum):
    """Unified visual display status scale (thresholds remain indicator-specific)."""

    UNKNOWN = "UNKNOWN"
    FAVORABLE = "FAVORABLE"
    WATCH = "WATCH"
    ABNORMAL = "ABNORMAL"
    CONCERNING = "CONCERNING"
    URGENT = "URGENT"


class AlertState(StrEnum):
    """Finite state machine states for alert tracking."""

    UNKNOWN = "UNKNOWN"
    NORMAL = "NORMAL"
    WATCH = "WATCH"
    ABNORMAL = "ABNORMAL"
    CRITICAL = "CRITICAL"
    RESOLVED = "RESOLVED"


class ReferenceCategory(StrEnum):
    """Distinguishes types of scientific references; never treated as equivalent."""

    POPULATION_REFERENCE_INTERVAL = "population_reference_interval"
    SCREENING_THRESHOLD = "screening_threshold"
    DIAGNOSTIC_THRESHOLD = "diagnostic_threshold"
    RISK_THRESHOLD = "risk_threshold"
    TREATMENT_TARGET = "treatment_target"
    PROGNOSTIC_THRESHOLD = "prognostic_threshold"
    RESEARCH_OPTIMAL_RANGE = "research_optimal_range"


class ConfidenceLevel(StrEnum):
    """Transparent qualitative uncertainty levels."""

    HIGH_CONFIDENCE = "HIGH_CONFIDENCE"
    MODERATE_CONFIDENCE = "MODERATE_CONFIDENCE"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


class EuropeanRiskRegion(StrEnum):
    """ESC SCORE2 / SCORE2-OP cardiovascular risk region classification."""

    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"
    NON_EUROPEAN = "non_european"
    NOT_PROVIDED = "not_provided"


class MeasurementType(StrEnum):
    """Canonical anthropometric and cardiovascular observation types."""

    WEIGHT = "weight"
    HEIGHT = "height"
    WAIST_CIRCUMFERENCE = "waist_circumference"
    HIP_CIRCUMFERENCE = "hip_circumference"
    NECK_CIRCUMFERENCE = "neck_circumference"
    CHEST_CIRCUMFERENCE = "chest_circumference"
    ARM_CIRCUMFERENCE = "arm_circumference"
    THIGH_CIRCUMFERENCE = "thigh_circumference"
    CALF_CIRCUMFERENCE = "calf_circumference"
    SAGITTAL_ABDOMINAL_DIAMETER = "sagittal_abdominal_diameter"
    SYSTOLIC_BP = "systolic_bp"
    DIASTOLIC_BP = "diastolic_bp"
    RESTING_HEART_RATE = "resting_heart_rate"
    VO2MAX = "vo2max"
    GRIP_STRENGTH = "grip_strength"
    CUSTOM = "custom"


class LabCategory(StrEnum):
    HEMATOLOGY = "hematology"
    GLYCEMIC_METABOLIC = "glycemic_metabolic"
    LIPID_PROFILE = "lipid_profile"
    RENAL = "renal"
    HEPATIC = "hepatic"
    INFLAMMATION = "inflammation"
    OTHER = "other"


# Canonical laboratory markers grouped by panel
LAB_MARKERS_BY_CATEGORY: dict[LabCategory, list[str]] = {
    LabCategory.HEMATOLOGY: [
        "rbc",
        "hemoglobin",
        "hematocrit",
        "mcv",
        "mch",
        "mchc",
        "rdw",
        "wbc",
        "neutrophils",
        "eosinophils",
        "basophils",
        "lymphocytes",
        "monocytes",
        "platelets",
        "immature_granulocytes",
        "nrbc",
    ],
    LabCategory.GLYCEMIC_METABOLIC: [
        "fasting_glucose",
        "hba1c",
        "fasting_insulin",
        "c_peptide",
        "fructosamine",
    ],
    LabCategory.LIPID_PROFILE: [
        "total_cholesterol",
        "ldl_cholesterol",
        "hdl_cholesterol",
        "triglycerides",
        "non_hdl_cholesterol",
        "apob",
        "apoa1",
        "lipoprotein_a",
    ],
    LabCategory.RENAL: [
        "creatinine",
        "egfr",
        "cystatin_c",
        "urinary_albumin",
        "urinary_creatinine",
        "uacr",
        "urea",
    ],
    LabCategory.HEPATIC: [
        "alt",
        "ast",
        "ggt",
        "alkaline_phosphatase",
        "bilirubin_total",
        "bilirubin_direct",
        "albumin",
    ],
    LabCategory.INFLAMMATION: [
        "crp_standard",
        "hs_crp",
        "esr",
    ],
    LabCategory.OTHER: [
        "uric_acid",
        "sodium",
        "potassium",
        "chloride",
        "calcium",
        "magnesium",
        "phosphate",
        "ferritin",
        "tsh",
        "free_t4",
        "vitamin_d",
    ],
}
