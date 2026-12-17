"""Bilingual (EN/FR) clinical labels and elapsed-duration formatters for PDF reports."""

from __future__ import annotations

from datetime import datetime

PANEL_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "hematology": "Hematology",
        "glycemic_metabolic": "Glycemic & Metabolic",
        "lipid_profile": "Lipid Profile",
        "renal": "Renal Markers",
        "hepatic": "Hepatic Markers",
        "inflammation": "Inflammation",
        "other": "Other Biomarkers",
    },
    "fr": {
        "hematology": "Hématologie",
        "glycemic_metabolic": "Glycémie & Métabolisme",
        "lipid_profile": "Bilan Lipidique",
        "renal": "Bilan Rénal",
        "hepatic": "Bilan Hépatique",
        "inflammation": "Inflammation",
        "other": "Autres Biomarqueurs",
    },
}

PANEL_ORDER: list[str] = [
    "glycemic_metabolic",
    "lipid_profile",
    "renal",
    "hepatic",
    "inflammation",
    "hematology",
    "other",
]

MARKER_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "rbc": "Red Blood Cells (RBC)",
        "hemoglobin": "Hemoglobin (Hb)",
        "hematocrit": "Hematocrit (Hct)",
        "mcv": "MCV — Mean Corpuscular Volume",
        "mch": "MCH — Mean Corpuscular Hemoglobin",
        "mchc": "MCHC — Mean Corpuscular Hemoglobin Concentration",
        "rdw": "RDW — Red Cell Distribution Width",
        "wbc": "White Blood Cells (WBC)",
        "neutrophils": "Neutrophils (NEU)",
        "eosinophils": "Eosinophils (EOS)",
        "basophils": "Basophils (BAS)",
        "lymphocytes": "Lymphocytes (LYM)",
        "monocytes": "Monocytes (MON)",
        "platelets": "Platelets (PLT)",
        "immature_granulocytes": "Immature Granulocytes (IG)",
        "nrbc": "Nucleated Red Blood Cells (NRBC)",
        "fasting_glucose": "Fasting Glucose",
        "hba1c": "HbA1c (Glycated Hemoglobin)",
        "fasting_insulin": "Fasting Insulin",
        "c_peptide": "C-Peptide",
        "fructosamine": "Fructosamine",
        "total_cholesterol": "Total Cholesterol (TC)",
        "ldl_cholesterol": "LDL Cholesterol (LDL-C)",
        "hdl_cholesterol": "HDL Cholesterol (HDL-C)",
        "triglycerides": "Triglycerides (TG)",
        "non_hdl_cholesterol": "Non-HDL Cholesterol",
        "apob": "Apolipoprotein B (ApoB)",
        "apoa1": "Apolipoprotein A1 (ApoA1)",
        "lipoprotein_a": "Lipoprotein(a) — Lp(a)",
        "creatinine": "Serum Creatinine",
        "egfr": "eGFR — Estimated Glomerular Filtration Rate",
        "cystatin_c": "Cystatin C",
        "urinary_albumin": "Urinary Albumin (Microalbumin)",
        "urinary_creatinine": "Urinary Creatinine",
        "uacr": "uACR — Urine Albumin-to-Creatinine Ratio",
        "urea": "Blood Urea",
        "alt": "ALT — Alanine Aminotransferase",
        "ast": "AST — Aspartate Aminotransferase",
        "ggt": "GGT — Gamma-Glutamyl Transferase",
        "alkaline_phosphatase": "ALP — Alkaline Phosphatase",
        "bilirubin_total": "Total Bilirubin",
        "bilirubin_direct": "Direct (Conjugated) Bilirubin",
        "albumin": "Serum Albumin",
        "crp_standard": "Standard CRP (C-Reactive Protein)",
        "hs_crp": "hs-CRP — High-Sensitivity CRP",
        "esr": "ESR — Erythrocyte Sedimentation Rate",
        "uric_acid": "Uric Acid",
        "sodium": "Sodium (Na+)",
        "potassium": "Potassium (K+)",
        "chloride": "Chloride (Cl-)",
        "calcium": "Calcium (Ca2+)",
        "magnesium": "Magnesium (Mg2+)",
        "phosphate": "Phosphate / Phosphorus",
        "ferritin": "Ferritin",
        "tsh": "TSH — Thyroid-Stimulating Hormone",
        "free_t4": "Free T4 (FT4)",
        "vitamin_d": "Vitamin D (25-OH Vitamin D)",
    },
    "fr": {
        "rbc": "Globules rouges / Hématies (GR)",
        "hemoglobin": "Hémoglobine (Hb)",
        "hematocrit": "Hématocrite (Ht)",
        "mcv": "VGM — Volume globulaire moyen",
        "mch": "TCMH — Teneur corpusculaire moyenne en hémoglobine",
        "mchc": "CCMH — Concentration corpusculaire moyenne en hémoglobine",
        "rdw": "IDR / RDW — Indice de distribution des globules rouges",
        "wbc": "Globules blancs / Leucocytes (GB)",
        "neutrophils": "Polynucléaires neutrophiles (PNN)",
        "eosinophils": "Polynucléaires éosinophiles (PNE)",
        "basophils": "Polynucléaires basophiles (PNB)",
        "lymphocytes": "Lymphocytes",
        "monocytes": "Monocytes",
        "platelets": "Plaquettes (Thrombocytes)",
        "immature_granulocytes": "Granulocytes immatures (IG)",
        "nrbc": "Érythroblastes (NRBC)",
        "fasting_glucose": "Glycémie à jeun",
        "hba1c": "Hémoglobine glyquée (HbA1c)",
        "fasting_insulin": "Insulinémie à jeun",
        "c_peptide": "Peptide C",
        "fructosamine": "Fructosamine",
        "total_cholesterol": "Cholestérol total (CT)",
        "ldl_cholesterol": "Cholestérol LDL (LDL-c)",
        "hdl_cholesterol": "Cholestérol HDL (HDL-c)",
        "triglycerides": "Triglycérides (TG)",
        "non_hdl_cholesterol": "Cholestérol non-HDL",
        "apob": "Apolipoprotéine B (ApoB)",
        "apoa1": "Apolipoprotéine A1 (ApoA1)",
        "lipoprotein_a": "Lipoprotéine(a) — Lp(a)",
        "creatinine": "Créatinine sérique",
        "egfr": "DFGe — Débit de filtration glomérulaire estimé",
        "cystatin_c": "Cystatine C",
        "urinary_albumin": "Microalbuminurie (Albumine urinaire)",
        "urinary_creatinine": "Créatininurie (Créatinine urinaire)",
        "uacr": "RAC — Rapport albumine/créatinine urinaire",
        "urea": "Urée sanguine",
        "alt": "ALAT / TGP — Alanine aminotransférase",
        "ast": "ASAT / TGO — Aspartate aminotransférase",
        "ggt": "Gamma-GT (GGT)",
        "alkaline_phosphatase": "PAL — Phosphatases alcalines",
        "bilirubin_total": "Bilirubine totale",
        "bilirubin_direct": "Bilirubine directe (conjuguée)",
        "albumin": "Albumine sérique",
        "crp_standard": "CRP standard (Protéine C-réactive)",
        "hs_crp": "CRP-us / hs-CRP — CRP ultrasensible",
        "esr": "VS — Vitesse de sédimentation",
        "uric_acid": "Acide urique (Uricémie)",
        "sodium": "Sodium (Natrémie, Na+)",
        "potassium": "Potassium (Kaliémie, K+)",
        "chloride": "Chlore (Chlorémie, Cl-)",
        "calcium": "Calcium (Calcémie, Ca2+)",
        "magnesium": "Magnésium (Magnésémie, Mg2+)",
        "phosphate": "Phosphore / Phosphates (Phosphorémie)",
        "ferritin": "Ferritine (Ferritinémie)",
        "tsh": "TSH — Hormone thyréostimulante",
        "free_t4": "T4 libre (T4L / FT4)",
        "vitamin_d": "Vitamine D (25-OH-Vitamine D)",
    },
}

MEASUREMENT_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "weight": "Body Weight",
        "height": "Height",
        "waist_circumference": "Waist Circumference",
        "hip_circumference": "Hip Circumference",
        "neck_circumference": "Neck Circumference",
        "chest_circumference": "Chest Circumference",
        "arm_circumference": "Arm Circumference",
        "thigh_circumference": "Thigh Circumference",
        "calf_circumference": "Calf Circumference",
        "sagittal_abdominal_diameter": "Sagittal Abdominal Diameter",
        "grip_strength": "Handgrip Strength",
        "systolic_bp": "Systolic Blood Pressure (SBP)",
        "diastolic_bp": "Diastolic Blood Pressure (DBP)",
        "resting_heart_rate": "Resting Heart Rate (RHR)",
        "vo2max": "VO2max",
        "custom": "Custom Measurement",
    },
    "fr": {
        "weight": "Poids corporel",
        "height": "Taille",
        "waist_circumference": "Tour de taille",
        "hip_circumference": "Tour de hanches",
        "neck_circumference": "Tour de cou",
        "chest_circumference": "Tour de poitrine",
        "arm_circumference": "Tour de bras",
        "thigh_circumference": "Tour de cuisse",
        "calf_circumference": "Tour de mollet",
        "sagittal_abdominal_diameter": "Diamètre abdominal sagittal",
        "grip_strength": "Force de préhension",
        "systolic_bp": "PA Systolique (PAS)",
        "diastolic_bp": "PA Diastolique (PAD)",
        "resting_heart_rate": "Fréquence cardiaque au repos",
        "vo2max": "VO2max",
        "custom": "Mesure personnalisée",
    },
}

BODY_COMP_FIELDS: list[tuple[str, str, str, str]] = [
    ("total_body_mass_kg", "Total Body Mass", "Masse corporelle totale", "kg"),
    ("body_fat_percentage", "Body Fat Percentage", "Masse grasse (%)", "%"),
    ("fat_mass_kg", "Fat Mass", "Masse grasse", "kg"),
    ("fat_free_mass_kg", "Fat-Free Mass (FFM)", "Masse non grasse (FFM)", "kg"),
    ("lean_mass_kg", "Lean Mass", "Masse maigre", "kg"),
    ("skeletal_muscle_mass_kg", "Skeletal Muscle Mass (SMM)", "Masse musculaire squelettique (SMM)", "kg"),
    ("appendicular_lean_mass_kg", "Appendicular Lean Mass (ALM)", "Masse maigre appendiculaire (ALM)", "kg"),
    ("visceral_adipose_estimate", "Visceral Adipose Estimate", "Estimation graisse viscérale", ""),
    ("total_body_water_pct", "Total Body Water", "Eau corporelle totale", "%"),
    ("bone_mass_kg", "Bone Mass Estimate", "Estimation masse osseuse", "kg"),
    ("phase_angle_deg", "Phase Angle", "Angle de phase", "°"),
]


def label_marker(code: str, loc: str) -> str:
    return MARKER_LABELS.get(loc, MARKER_LABELS["en"]).get(code, code.replace("_", " "))


def label_panel(code: str, loc: str) -> str:
    return PANEL_LABELS.get(loc, PANEL_LABELS["en"]).get(code, code.replace("_", " "))


def label_measurement(code: str, loc: str, custom_label: str | None = None) -> str:
    if custom_label:
        return custom_label
    return MEASUREMENT_LABELS.get(loc, MEASUREMENT_LABELS["en"]).get(code, code.replace("_", " "))


def format_num(value: float | None, loc: str, decimals: int = 2) -> str:
    if value is None:
        return "—"
    formatted = f"{value:.{decimals}f}".rstrip("0").rstrip(".")
    if formatted == "-0":
        formatted = "0"
    if loc == "fr":
        formatted = formatted.replace(".", ",")
    return formatted


def format_date_short(dt: datetime, loc: str) -> str:
    if loc == "fr":
        return dt.strftime("%d/%m/%Y")
    return dt.strftime("%Y-%m-%d")


def format_elapsed(dt_from: datetime, dt_to: datetime, loc: str, *, prefix_plus: bool = True) -> str:
    """Format elapsed duration between two dates cleanly in FR or EN (e.g. '+2 mois', '+5 mois 10 j')."""
    seconds = (dt_to - dt_from).total_seconds()
    days = int(round(seconds / 86400.0))
    prefix = "+" if prefix_plus and days > 0 else ""

    if days <= 0:
        hours = int(round(seconds / 3600.0))
        if hours <= 0:
            return "même jour" if loc == "fr" else "same day"
        return f"{'+' if prefix_plus else ''}{hours} h"

    if days < 30:
        if loc == "fr":
            return f"{prefix}{days} j" if days > 1 else f"{prefix}1 jour"
        return f"{prefix}{days} d" if days > 1 else f"{prefix}1 day"

    if days < 365:
        months = int(round(days / 30.4375))
        if months >= 12:
            return f"{prefix}1 an" if loc == "fr" else f"{prefix}1 yr"
        rem_days = days - int(months * 30.4375)
        if abs(rem_days) <= 4:
            return f"{prefix}{months} mois" if loc == "fr" else f"{prefix}{months} mo"
        whole_months = int(days // 30.4375)
        rem = int(round(days - whole_months * 30.4375))
        if rem <= 2 or whole_months == 0:
            m = max(1, whole_months)
            return f"{prefix}{m} mois" if loc == "fr" else f"{prefix}{m} mo"
        return (
            f"{prefix}{whole_months} mois {rem} j"
            if loc == "fr"
            else f"{prefix}{whole_months} mo {rem} d"
        )

    years = int(days // 365.25)
    rem_months = int(round((days - years * 365.25) / 30.4375))
    if rem_months >= 12:
        years += 1
        rem_months = 0
    if loc == "fr":
        yr_str = f"{years} an" if years == 1 else f"{years} ans"
        return f"{prefix}{yr_str} {rem_months} mois" if rem_months > 0 else f"{prefix}{yr_str}"
    yr_str = f"{years} yr" if years == 1 else f"{years} yrs"
    return f"{prefix}{yr_str} {rem_months} mo" if rem_months > 0 else f"{prefix}{yr_str}"
