"""Authoritative single-variable urgent clinical alert criteria.

Urgent criteria never require multiple abnormal variables before raising an alert.
All thresholds are sourced from recognized clinical guidance (ESC, ADA, ESC/EAS, KDIGO)
and provide clear advice to seek prompt medical evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class UrgentAlertFinding:
    rule_id: str
    alert_key: str
    variable: str
    value: float
    unit: str
    threshold_description: str
    title_en: str
    title_fr: str
    message_en: str
    message_fr: str
    explanation_en: str
    explanation_fr: str
    scientific_reference: str
    classification_type: str = "urgent_care_criterion"


def evaluate_urgent_criteria(normalized_inputs: dict[str, Any]) -> list[UrgentAlertFinding]:
    """Evaluate authoritative urgent-care thresholds on isolated physiological values."""
    findings: list[UrgentAlertFinding] = []

    sbp = normalized_inputs.get("systolic_bp_mmhg")
    dbp = normalized_inputs.get("diastolic_bp_mmhg")
    if (sbp is not None and sbp >= 180.0) or (dbp is not None and dbp >= 120.0):
        val_str = f"{sbp or '?'} / {dbp or '?'} mmHg"
        findings.append(
            UrgentAlertFinding(
                rule_id="URG_BP_CRISIS",
                alert_key="urgent:hypertensive_crisis",
                variable="blood_pressure",
                value=float(sbp if (sbp is not None and sbp >= 180.0) else dbp),
                unit="mmHg",
                threshold_description="SBP >= 180 mmHg or DBP >= 120 mmHg (ESC 2024 / AHA)",
                title_en="Urgent: Severely Elevated Blood Pressure (>= 180/120 mmHg)",
                title_fr="Urgent : Pression Artérielle Sévèrement Élevée (>= 180/120 mmHg)",
                message_en=(
                    f"Recorded blood pressure ({val_str}) meets the hypertensive crisis threshold (>= 180/120 mmHg). "
                    "Repeat calmly after 5 minutes; if it remains >= 180/120 mmHg — or immediately if chest pain, "
                    "shortness of breath, neurological symptoms, or vision changes occur — seek urgent medical care."
                ),
                message_fr=(
                    f"La pression artérielle enregistrée ({val_str}) atteint le seuil de crise hypertensive (>= 180/120 mmHg). "
                    "Répétez la mesure au repos après 5 minutes ; si elle reste >= 180/120 mmHg — ou immédiatement en cas de douleur thoracique, "
                    "essoufflement ou symptôme neurologique — consultez en urgence."
                ),
                explanation_en="Severely elevated blood pressure carries acute cardiovascular and end-organ risk.",
                explanation_fr="Une pression artérielle très élevée expose à un risque cardiovasculaire et d'atteinte d'organes aigu.",
                scientific_reference="McEvoy JW et al. 2024 ESC Guidelines for Elevated BP and Hypertension. Eur Heart J. 2024;45:3912-4018. DOI: 10.1093/eurheartj/ehae178.",
            )
        )

    fpg = normalized_inputs.get("fasting_glucose_mmol_l")
    if fpg is not None and fpg >= 13.9:
        findings.append(
            UrgentAlertFinding(
                rule_id="URG_SEVERE_HYPERGLYCEMIA",
                alert_key="urgent:severe_hyperglycemia",
                variable="fasting_glucose",
                value=float(fpg),
                unit="mmol/L",
                threshold_description="Glucose >= 13.9 mmol/L (250 mg/dL) (ADA Standards of Care)",
                title_en="Urgent: Severe Hyperglycemia (>= 13.9 mmol/L)",
                title_fr="Urgent : Hyperglycémie Sévère (>= 13,9 mmol/L)",
                message_en=(
                    f"Glucose ({fpg:.2f} mmol/L / {fpg * 18.0182:.0f} mg/dL) is markedly elevated. "
                    "Seek prompt medical evaluation, especially if experiencing excessive thirst, nausea, vomiting, abdominal pain, or rapid breathing."
                ),
                message_fr=(
                    f"La glycémie ({fpg:.2f} mmol/L) est très élevée. Consultez rapidement un médecin, "
                    "en particulier en présence de soif intense, nausées, vomissements ou douleurs abdominales."
                ),
                explanation_en="Marked hyperglycemia may require urgent assessment to exclude diabetic ketoacidosis or hyperosmolar state.",
                explanation_fr="Une hyperglycémie sévère nécessite une évaluation médicale rapide pour écarter une décompensation aiguë.",
                scientific_reference="ADA Professional Practice Committee. Standards of Care in Diabetes. Diabetes Care. 2025. DOI: 10.2337/dc25-S002.",
            )
        )
    elif fpg is not None and fpg < 3.0:
        findings.append(
            UrgentAlertFinding(
                rule_id="URG_LEVEL2_HYPOGLYCEMIA",
                alert_key="urgent:severe_hypoglycemia",
                variable="fasting_glucose",
                value=float(fpg),
                unit="mmol/L",
                threshold_description="Glucose < 3.0 mmol/L (54 mg/dL) — Level 2 Hypoglycemia (ADA)",
                title_en="Urgent: Clinically Significant Hypoglycemia (< 3.0 mmol/L)",
                title_fr="Urgent : Hypoglycémie Cliniquement Significative (< 3,0 mmol/L)",
                message_en=(
                    f"Glucose ({fpg:.2f} mmol/L / {fpg * 18.0182:.0f} mg/dL) is below 3.0 mmol/L (Level 2 hypoglycemia). "
                    "Verify the result and seek prompt medical advice, or emergency care if symptomatic."
                ),
                message_fr=(
                    f"La glycémie ({fpg:.2f} mmol/L) est inférieure à 3,0 mmol/L (hypoglycémie de niveau 2). "
                    "Vérifiez le résultat et demandez un avis médical rapide, voire urgent en cas de symptômes."
                ),
                explanation_en="Plasma glucose < 3.0 mmol/L is associated with neuroglycopenic risk and warrants prompt clinical attention.",
                explanation_fr="Une glycémie < 3,0 mmol/L expose à un risque neuroglycopénique nécessitant une prise en charge rapide.",
                scientific_reference="ADA Professional Practice Committee. Standards of Care in Diabetes — Glycemic Goals and Hypoglycemia. 2025.",
            )
        )

    tg = normalized_inputs.get("triglycerides_mmol_l")
    if tg is not None and tg >= 10.0:
        findings.append(
            UrgentAlertFinding(
                rule_id="URG_SEVERE_HYPERTRIGLYCERIDEMIA",
                alert_key="urgent:severe_hypertriglyceridemia",
                variable="triglycerides",
                value=float(tg),
                unit="mmol/L",
                threshold_description="Triglycerides >= 10.0 mmol/L (~885 mg/dL) (ESC/EAS 2019)",
                title_en="Urgent: Severe Hypertriglyceridemia (>= 10.0 mmol/L)",
                title_fr="Urgent : Hypertriglycéridémie Sévère (>= 10,0 mmol/L)",
                message_en=(
                    f"Triglycerides ({tg:.2f} mmol/L) exceed 10.0 mmol/L, a recognized threshold associated with elevated risk of acute pancreatitis. "
                    "Consult a physician promptly; seek emergency care if severe abdominal pain develops."
                ),
                message_fr=(
                    f"Les triglycérides ({tg:.2f} mmol/L) dépassent 10,0 mmol/L, seuil associé à un risque accru de pancréatite aiguë. "
                    "Consultez rapidement un médecin (ou les urgences en cas de douleur abdominale intense)."
                ),
                explanation_en="ESC/EAS guidelines highlight TG > 10 mmol/L as carrying substantial acute pancreatitis risk.",
                explanation_fr="Les recommandations ESC/EAS identifient des TG > 10 mmol/L comme à risque significatif de pancréatite aiguë.",
                scientific_reference="Mach F et al. 2019 ESC/EAS Guidelines for Dyslipidaemias. Eur Heart J. 2020;41:111-188. DOI: 10.1093/eurheartj/ehz455.",
            )
        )

    egfr = normalized_inputs.get("egfr")
    if egfr is not None and egfr < 30.0:
        findings.append(
            UrgentAlertFinding(
                rule_id="URG_SEVERE_EGFR",
                alert_key="urgent:severely_decreased_egfr",
                variable="egfr",
                value=float(egfr),
                unit="mL/min/1.73m²",
                threshold_description="eGFR < 30 mL/min/1.73m² (KDIGO G4/G5 threshold)",
                title_en="Urgent: Severely Reduced Estimated Kidney Function (eGFR < 30)",
                title_fr="Urgent : Fonction Rénale Estimée Sévèrement Réduite (DFGe < 30)",
                message_en=(
                    f"Estimated GFR ({egfr:.1f} mL/min/1.73m²) is below 30 mL/min/1.73m². "
                    "This warrants prompt clinical review with a physician or nephrologist to evaluate acute vs chronic kidney impairment."
                ),
                message_fr=(
                    f"Le DFGe ({egfr:.1f} mL/min/1,73m²) est inférieur à 30 mL/min/1,73m². "
                    "Une évaluation médicale rapide s'impose pour distinguer une atteinte aiguë d'une maladie rénale chronique."
                ),
                explanation_en="KDIGO recommends prompt specialist referral and verification when eGFR falls below 30 mL/min/1.73m².",
                explanation_fr="KDIGO recommande une évaluation rapide et un avis néphrologique lorsque le DFGe est inférieur à 30.",
                scientific_reference="KDIGO 2024 Clinical Practice Guideline for CKD. Kidney Int. 2024. DOI: 10.1016/j.kint.2023.10.018.",
            )
        )

    return findings
