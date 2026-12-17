"""Combined multi-factor risk rule engine with strict anti-double-counting architecture.

Design safeguards:
1. Correlated indicators are collapsed into independent physiological domains so BMI, WHtR, BRI, and WC
   are NEVER double-counted as four independent risk factors.
2. Rules NEVER output automated diagnoses (e.g., never diagnoses metabolic syndrome, diabetes, or CVD).
3. Every rule has complete structured metadata: ID, version, date, required variables, threshold source,
   evidence level, scientific reference, limitations, and bilingual messages/explanations.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any


@dataclass(frozen=True)
class CombinedRuleDefinition:
    rule_id: str
    name: str
    name_fr: str
    required_variables: list[str]
    conditions_summary: str
    threshold_source: str
    population: str
    severity: str  # WATCH, ABNORMAL, CONCERNING
    alert_message_en: str
    alert_message_fr: str
    explanation_en: str
    explanation_fr: str
    scientific_reference: str
    evidence_level: str
    limitations: str
    date_introduced: date
    rule_version: str
    classification_type: str = "risk_association"


@dataclass
class CombinedAlertFinding:
    rule: CombinedRuleDefinition
    triggered_variables: dict[str, Any]
    thresholds_used: dict[str, Any]
    domain_count: int = 0
    matched_domains: list[str] = field(default_factory=list)


COMBINED_RULE_CATALOG: list[CombinedRuleDefinition] = [
    CombinedRuleDefinition(
        rule_id="COMB_CARDIOMETABOLIC_CLUSTER",
        name="Multi-Domain Cardiometabolic Risk Cluster (>= 3 Independent Domains)",
        name_fr="Regroupement de Facteurs Cardiométaboliques (>= 3 Domaines Indépendants)",
        required_variables=["central_adiposity", "triglycerides", "hdl_cholesterol", "blood_pressure", "glycemic_markers"],
        conditions_summary=(
            ">= 3 distinct physiological domains simultaneously unfavorable among: "
            "(1) Central adiposity (WC >= 94/80 cm or WHtR >= 0.50), "
            "(2) Elevated fasting TG (>= 1.7 mmol/L), "
            "(3) Low HDL-C (< 1.0 male / < 1.2 female mmol/L), "
            "(4) Elevated BP (SBP >= 130 or DBP >= 85 mmHg), "
            "(5) Dysglycemia (FPG >= 5.6 mmol/L or HbA1c >= 5.7%)."
        ),
        threshold_source="Alberti et al. Harmonized Cardiometabolic Risk Criteria (Circulation 2009) & ESC Prevention 2021",
        population="Adults >= 18 years (waist cut-offs calibrated for Europid adults where ethnicity not specified)",
        severity="CONCERNING",
        alert_message_en=(
            "Several independent cardiometabolic risk domains are simultaneously unfavorable. "
            "This co-occurrence warrants a structured medical assessment of overall cardiometabolic risk. "
            "(Informational risk pattern — not a clinical diagnosis.)"
        ),
        alert_message_fr=(
            "Plusieurs domaines indépendants de risque cardiométabolique sont simultanément défavorables. "
            "Cette association justifie un bilan médical structuré du risque cardiométabolique global. "
            "(Indicateur de risque — ne constitue pas un diagnostic médical.)"
        ),
        explanation_en=(
            "Each correlated family of indicators (e.g., WHtR, BRI, and waist circumference) is counted at most once "
            "to prevent double-counting. Clustering across >= 3 independent cardiometabolic axes is associated with "
            "higher long-term cardiovascular and type 2 diabetes risk than isolated single-variable abnormalities."
        ),
        explanation_fr=(
            "Chaque famille d'indicateurs corrélés (p. ex. WHtR, BRI, tour de taille) n'est comptée qu'une seule fois. "
            "Le cumul d'anomalies sur >= 3 axes indépendants est associé à un risque cardiométabolique plus élevé."
        ),
        scientific_reference="Alberti KGMM, Eckel RH, Grundy SM, et al. Harmonizing the Metabolic Syndrome. Circulation. 2009;120(16):1640-1645. DOI: 10.1161/CIRCULATIONAHA.109.192644.",
        evidence_level="International Joint Scientific Statement (IDF/NHLBI/AHA/WHF/IAS/IASO)",
        limitations="Does not establish a formal diagnosis; medications (antihypertensives, lipid-lowering or glucose-lowering drugs) must be integrated clinically.",
        date_introduced=date(2026, 11, 27),
        rule_version="1.0.0",
        classification_type="risk_association",
    ),
    CombinedRuleDefinition(
        rule_id="COMB_HYPERTRIGLYCERIDEMIC_WAIST",
        name="Central Adiposity + Elevated Triglycerides Co-Occurrence",
        name_fr="Coexistence Adiposité Centrale + Triglycérides Élevés",
        required_variables=["waist_circumference or whtr", "triglycerides"],
        conditions_summary="Unfavorable central adiposity (WHtR >= 0.50 or sex-specific WC) combined with fasting TG >= 1.7 mmol/L.",
        threshold_source="Lemieux et al. (Circulation 2000) / ESC/EAS 2019",
        population="Adults",
        severity="ABNORMAL",
        alert_message_en=(
            "Central adiposity and elevated triglycerides coexist. This pattern is frequently associated with visceral lipid accumulation "
            "and insulin resistance; consider reviewing your complete metabolic profile with a healthcare professional."
        ),
        alert_message_fr=(
            "Une adiposité centrale augmentée et des triglycérides élevés coexistent. Ce profil est souvent associé à une accumulation lipidique viscérale ; "
            "envisagez de faire le point sur votre bilan métabolique complet avec un professionnel de santé."
        ),
        explanation_en=(
            "The 'hypertriglyceridemic waist' phenotype pairs an anthropometric marker of abdominal fat with elevated fasting triglycerides, "
            "improving identification of atherogenic dyslipidemia compared with waist circumference alone."
        ),
        explanation_fr=(
            "Le phénotype « taille hypertriglycéridémique » associe adiposité abdominale et triglycérides élevés, "
            "améliorant le repérage d'une dyslipidémie athérogène."
        ),
        scientific_reference="Lemieux I, Pascot A, Couillard C, et al. Hypertriglyceridemic waist: a marker of the atherogenic metabolic triad. Circulation. 2000;102(2):179-184. DOI: 10.1161/01.CIR.102.2.179.",
        evidence_level="Prospective & Cross-Sectional Validation Studies",
        limitations="Requires fasting triglycerides; non-fasting samples transiently elevate TG and are excluded.",
        date_introduced=date(2026, 11, 27),
        rule_version="1.0.0",
        classification_type="screening_indication",
    ),
    CombinedRuleDefinition(
        rule_id="COMB_CENTRAL_ADIPOSITY_DYSGLYCEMIA",
        name="Central Adiposity + Unfavorable Glycemic Markers",
        name_fr="Adiposité Centrale + Marqueurs Glycémiques Défavorables",
        required_variables=["waist_circumference or whtr", "hba1c or fasting_glucose"],
        conditions_summary="Unfavorable central adiposity combined with HbA1c >= 5.7% or fasting glucose >= 5.6 mmol/L.",
        threshold_source="ADA 2025 / NICE WHtR NG246",
        population="Adults",
        severity="ABNORMAL",
        alert_message_en=(
            "Central adiposity coexists with elevated glycemic markers (HbA1c or fasting glucose). "
            "Discussing longitudinal metabolic monitoring with a healthcare professional is advisable."
        ),
        alert_message_fr=(
            "Une adiposité centrale coexiste avec des marqueurs glycémiques élevés (HbA1c ou glycémie à jeun). "
            "Un suivi métabolique discuté avec un professionnel de santé est recommandé."
        ),
        explanation_en="Elevated abdominal adiposity combined with prediabetic/elevated glycemia reflects heightened cardiometabolic load.",
        explanation_fr="L'association adiposité abdominale + dysglycémie reflète une charge cardiométabolique accrue.",
        scientific_reference="ADA Standards of Care in Diabetes (2025) & Ashwell et al. Obes Rev 2012;13:275-286.",
        evidence_level="Clinical Practice Guidelines",
        limitations="Isolated elevated glucose requires laboratory confirmation and fasting verification.",
        date_introduced=date(2026, 11, 27),
        rule_version="1.0.0",
        classification_type="risk_association",
    ),
    CombinedRuleDefinition(
        rule_id="COMB_SARCOPENIC_ADIPOSITY_SIGNAL",
        name="Excess Adiposity + Low Lean/Muscle Mass Signal",
        name_fr="Signal d'Adiposité Élevée + Masse Maigre/Musculaire Basse",
        required_variables=["fmi or whtr", "ffmi or almi or smi_height"],
        conditions_summary="Elevated adiposity (WHtR >= 0.50 or elevated FMI) combined with low lean/muscle index (FFMI < 17/15 or ALMI < 7.0/5.5).",
        threshold_source="ESPEN & EASO Sarcopenic Obesity Consensus (Donini et al. 2022) / EWGSOP2 2019",
        population="Adults with body-composition assessment",
        severity="ABNORMAL",
        alert_message_en=(
            "Elevated adiposity coexists with a low lean or skeletal muscle mass index. "
            "In this physiological profile, preserving or rebuilding lean mass is especially important; "
            "focusing solely on scale weight reduction could worsen lean-mass depletion."
        ),
        alert_message_fr=(
            "Une adiposité élevée coexiste avec un indice de masse maigre ou musculaire bas. "
            "Dans ce profil, la préservation de la masse maigre est prioritaire ; viser uniquement une baisse du poids total serait inadapté."
        ),
        explanation_en=(
            "ESPEN/EASO consensus emphasizes screening for altered body composition where high fat mass and low muscle mass coexist, "
            "especially because BMI alone often obscures muscle loss."
        ),
        explanation_fr=(
            "Le consensus ESPEN/EASO souligne l'importance de repérer la coexistence excès adipeux + faible masse musculaire, "
            "souvent masquée par l'IMC seul."
        ),
        scientific_reference="Donini LM, Busetto L, Bischoff SC, et al. Definition and Diagnostic Criteria for Sarcopenic Obesity: ESPEN and EASO Consensus Statement. Obes Facts. 2022;15(3):321-335. DOI: 10.1159/000521241.",
        evidence_level="European Consensus Statement (ESPEN/EASO)",
        limitations="Formal sarcopenic obesity diagnosis also requires functional skeletal muscle strength testing (e.g., handgrip) and validated imaging/BIA cut-offs.",
        date_introduced=date(2026, 11, 27),
        rule_version="1.0.0",
        classification_type="screening_indication",
    ),
    CombinedRuleDefinition(
        rule_id="COMB_BP_ATHEROGENIC_LIPIDS",
        name="Elevated Blood Pressure + Atherogenic Lipid Profile",
        name_fr="Pression Artérielle Élevée + Profil Lipidique Athérogène",
        required_variables=["blood_pressure", "non_hdl_cholesterol or ldl_cholesterol or apob"],
        conditions_summary="BP >= 130/85 mmHg combined with Non-HDL-C >= 3.4 mmol/L or LDL-C >= 3.0 mmol/L.",
        threshold_source="ESC Prevention 2021 & ESC BP 2024 Guidelines",
        population="Adults",
        severity="ABNORMAL",
        alert_message_en=(
            "Elevated blood pressure and elevated atherogenic cholesterol coexist. "
            "Because cardiovascular risk factors act multiplicatively, reviewing total cardiovascular risk (e.g., SCORE2) with a clinician is recommended."
        ),
        alert_message_fr=(
            "Une pression artérielle élevée et un cholestérol athérogène élevé coexistent. "
            "Ces facteurs agissant de manière multiplicative, une évaluation médicale globale du risque cardiovasculaire est conseillée."
        ),
        explanation_en="Concomitant hypertension/elevated BP and elevated apoB-containing lipoproteins jointly accelerate vascular risk.",
        explanation_fr="La coexistence d'une PA élevée et de lipoprotéines athérogènes augmente conjointement le risque vasculaire.",
        scientific_reference="Visseren FLJ et al. 2021 ESC Guidelines on cardiovascular disease prevention. Eur Heart J. 2021;42(34):3227-3337. DOI: 10.1093/eurheartj/ehab484.",
        evidence_level="European Clinical Practice Guideline",
        limitations="Single office or home BP readings should be confirmed with repeated standardized measurements.",
        date_introduced=date(2026, 11, 27),
        rule_version="1.0.0",
        classification_type="risk_association",
    ),
]

COMBINED_RULES_BY_ID = {r.rule_id: r for r in COMBINED_RULE_CATALOG}


def evaluate_combined_rules(
    *,
    normalized_inputs: dict[str, Any],
    indicator_values: dict[str, float | None],
    sex: str = "not_provided",
) -> list[CombinedAlertFinding]:
    """Evaluate clinically grounded multi-factor rules without double-counting correlated variables."""
    findings: list[CombinedAlertFinding] = []

    # Collapse correlated indicators into distinct physiological domains
    wc = normalized_inputs.get("waist_cm")
    whtr = indicator_values.get("whtr")
    wc_thresh = 94.0 if sex == "male" else (80.0 if sex == "female" else None)

    central_adiposity_unfavorable = False
    central_details: dict[str, Any] = {}
    if whtr is not None and whtr >= 0.50:
        central_adiposity_unfavorable = True
        central_details["whtr"] = whtr
    if wc is not None and wc_thresh is not None and wc >= wc_thresh:
        central_adiposity_unfavorable = True
        central_details["waist_cm"] = round(wc, 1)

    tg = normalized_inputs.get("triglycerides_mmol_l")
    tg_fasting = normalized_inputs.get("triglycerides_fasting", "not_provided")
    tg_unfavorable = tg is not None and tg >= 1.7 and tg_fasting != "no"

    hdl = normalized_inputs.get("hdl_mmol_l")
    hdl_thresh = 1.0 if sex == "male" else (1.2 if sex == "female" else None)
    hdl_unfavorable = hdl is not None and hdl_thresh is not None and hdl < hdl_thresh

    sbp = normalized_inputs.get("systolic_bp_mmhg")
    dbp = normalized_inputs.get("diastolic_bp_mmhg")
    bp_unfavorable = (sbp is not None and sbp >= 130.0) or (dbp is not None and dbp >= 85.0)

    fpg = normalized_inputs.get("fasting_glucose_mmol_l")
    fpg_fasting = normalized_inputs.get("fasting_glucose_fasting", "not_provided")
    hba1c = normalized_inputs.get("hba1c_pct")
    glycemic_unfavorable = (
        (hba1c is not None and hba1c >= 5.7)
        or (fpg is not None and fpg >= 5.6 and fpg_fasting != "no")
    )

    # Rule 1: Multi-domain Cardiometabolic Cluster (>= 3 independent domains)
    domains_hit: list[str] = []
    trig_vars: dict[str, Any] = {}
    thresh_used: dict[str, Any] = {}

    if central_adiposity_unfavorable:
        domains_hit.append("central_adiposity")
        trig_vars.update(central_details)
        thresh_used["central_adiposity"] = f"WHtR >= 0.50 or WC >= {wc_thresh} cm"
    if tg_unfavorable:
        domains_hit.append("triglycerides")
        trig_vars["triglycerides_mmol_l"] = round(tg, 2)
        thresh_used["triglycerides"] = ">= 1.7 mmol/L (fasting)"
    if hdl_unfavorable:
        domains_hit.append("low_hdl")
        trig_vars["hdl_mmol_l"] = round(hdl, 2)
        thresh_used["hdl_cholesterol"] = f"< {hdl_thresh} mmol/L ({sex})"
    if bp_unfavorable:
        domains_hit.append("elevated_bp")
        if sbp is not None:
            trig_vars["systolic_bp_mmhg"] = round(sbp, 1)
        if dbp is not None:
            trig_vars["diastolic_bp_mmhg"] = round(dbp, 1)
        thresh_used["blood_pressure"] = "SBP >= 130 or DBP >= 85 mmHg"
    if glycemic_unfavorable:
        domains_hit.append("dysglycemia")
        if hba1c is not None:
            trig_vars["hba1c_pct"] = round(hba1c, 2)
        if fpg is not None:
            trig_vars["fasting_glucose_mmol_l"] = round(fpg, 2)
        thresh_used["glycemic"] = "HbA1c >= 5.7% or FPG >= 5.6 mmol/L"

    if len(domains_hit) >= 3:
        findings.append(
            CombinedAlertFinding(
                rule=COMBINED_RULES_BY_ID["COMB_CARDIOMETABOLIC_CLUSTER"],
                triggered_variables=trig_vars,
                thresholds_used=thresh_used,
                domain_count=len(domains_hit),
                matched_domains=domains_hit,
            )
        )

    # Rule 2: Hypertriglyceridemic waist (central adiposity + elevated TG)
    if central_adiposity_unfavorable and tg_unfavorable:
        findings.append(
            CombinedAlertFinding(
                rule=COMBINED_RULES_BY_ID["COMB_HYPERTRIGLYCERIDEMIC_WAIST"],
                triggered_variables={**central_details, "triglycerides_mmol_l": round(tg, 2)},
                thresholds_used={
                    "central_adiposity": f"WHtR >= 0.50 or WC >= {wc_thresh} cm",
                    "triglycerides": ">= 1.7 mmol/L (fasting)",
                },
                domain_count=2,
                matched_domains=["central_adiposity", "triglycerides"],
            )
        )

    # Rule 3: Central adiposity + dysglycemia
    if central_adiposity_unfavorable and glycemic_unfavorable:
        gly_vars = {}
        if hba1c is not None:
            gly_vars["hba1c_pct"] = round(hba1c, 2)
        if fpg is not None:
            gly_vars["fasting_glucose_mmol_l"] = round(fpg, 2)
        findings.append(
            CombinedAlertFinding(
                rule=COMBINED_RULES_BY_ID["COMB_CENTRAL_ADIPOSITY_DYSGLYCEMIA"],
                triggered_variables={**central_details, **gly_vars},
                thresholds_used={
                    "central_adiposity": "WHtR >= 0.50 or sex-specific WC",
                    "glycemic": "HbA1c >= 5.7% or FPG >= 5.6 mmol/L",
                },
                domain_count=2,
                matched_domains=["central_adiposity", "dysglycemia"],
            )
        )

    # Rule 4: Excess adiposity + low lean/muscle mass (sarcopenic adiposity screening signal)
    fmi = indicator_values.get("fmi")
    ffmi = indicator_values.get("ffmi")
    almi = indicator_values.get("almi")
    high_adiposity = central_adiposity_unfavorable or (
        fmi is not None and ((sex == "male" and fmi >= 9.0) or (sex == "female" and fmi >= 13.0))
    )
    low_lean = (
        (ffmi is not None and ((sex == "male" and ffmi < 17.0) or (sex == "female" and ffmi < 15.0)))
        or (almi is not None and ((sex == "male" and almi < 7.0) or (sex == "female" and almi < 5.5)))
    )
    if high_adiposity and low_lean:
        findings.append(
            CombinedAlertFinding(
                rule=COMBINED_RULES_BY_ID["COMB_SARCOPENIC_ADIPOSITY_SIGNAL"],
                triggered_variables={
                    **central_details,
                    **({"fmi": fmi} if fmi is not None else {}),
                    **({"ffmi": ffmi} if ffmi is not None else {}),
                    **({"almi": almi} if almi is not None else {}),
                },
                thresholds_used={
                    "adiposity": "WHtR >= 0.50 or high FMI",
                    "lean_mass": "FFMI < 17 (M)/15 (F) or ALMI < 7.0 (M)/5.5 (F) kg/m²",
                },
                domain_count=2,
                matched_domains=["excess_adiposity", "low_lean_mass"],
            )
        )

    # Rule 5: Elevated BP + Atherogenic lipids
    non_hdl = indicator_values.get("non_hdl_cholesterol")
    ldl = normalized_inputs.get("ldl_mmol_l")
    atherogenic_lipids = (non_hdl is not None and non_hdl >= 3.4) or (ldl is not None and ldl >= 3.0)
    if bp_unfavorable and atherogenic_lipids:
        findings.append(
            CombinedAlertFinding(
                rule=COMBINED_RULES_BY_ID["COMB_BP_ATHEROGENIC_LIPIDS"],
                triggered_variables={
                    **({"systolic_bp_mmhg": round(sbp, 1)} if sbp is not None else {}),
                    **({"diastolic_bp_mmhg": round(dbp, 1)} if dbp is not None else {}),
                    **({"non_hdl_mmol_l": non_hdl} if non_hdl is not None else {}),
                    **({"ldl_mmol_l": round(ldl, 2)} if ldl is not None else {}),
                },
                thresholds_used={
                    "blood_pressure": "SBP >= 130 or DBP >= 85 mmHg",
                    "lipids": "Non-HDL-C >= 3.4 mmol/L or LDL-C >= 3.0 mmol/L",
                },
                domain_count=2,
                matched_domains=["elevated_bp", "atherogenic_lipids"],
            )
        )

    return findings
