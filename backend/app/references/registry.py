"""Scientific Reference Registry with verified primary sources and indicator-specific thresholds.

Principles:
- Never fabricate DOIs or PMIDs. If an institutional report has no DOI, leave doi=None and provide the canonical URL.
- Distinguish reference categories (screening, diagnostic, risk, treatment target, population interval, research optimal).
- Allow reference updates independently of calculation formulas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from app.core.constants import ReferenceCategory, UniversalStatus


@dataclass(frozen=True)
class ThresholdBand:
    """Single indicator-specific threshold band tied to a verified scientific reference."""

    id: str
    indicator_id: str
    reference_id: str
    reference_category: ReferenceCategory
    lower_bound: float | None  # inclusive lower bound (None = -infinity)
    upper_bound: float | None  # exclusive upper bound unless upper_inclusive=True
    unit: str
    assigned_status: UniversalStatus
    label_en: str
    label_fr: str
    population: str = "general_adult"
    sex: str = "all"  # all, male, female
    age_min: int | None = None
    age_max: int | None = None
    region: str = "global"
    measurement_method: str | None = None
    upper_inclusive: bool = False


@dataclass(frozen=True)
class ReferenceEntry:
    """Verified primary scientific publication or clinical guideline entry."""

    id: str
    indicator_id: str
    reference_type: ReferenceCategory
    source_organization: str
    publication_title: str
    authors: str
    publication_year: int
    doi: str | None
    pmid: str | None
    url: str | None
    evidence_level: str
    verification_status: str = "verified"
    last_verification_date: date = date(2026, 11, 27)
    applicability_notes: str = ""
    thresholds: list[ThresholdBand] = field(default_factory=list)


SCIENTIFIC_REFERENCES: list[ReferenceEntry] = [
    ReferenceEntry(
        id="who_bmi_2000",
        indicator_id="bmi",
        reference_type=ReferenceCategory.SCREENING_THRESHOLD,
        source_organization="World Health Organization (WHO)",
        publication_title="Obesity: preventing and managing the global epidemic. WHO Technical Report Series 894",
        authors="WHO Consultation on Obesity",
        publication_year=2000,
        doi=None,
        pmid="11234459",
        url="https://iris.who.int/handle/10665/42330",
        evidence_level="International Consensus Guideline",
        applicability_notes="General adult population (>= 18 y); Asian populations may require lower BMI screening cut-offs (WHO 2004).",
        thresholds=[
            ThresholdBand("bmi_under", "bmi", "who_bmi_2000", ReferenceCategory.SCREENING_THRESHOLD, None, 18.5, "kg/m²", UniversalStatus.ABNORMAL, "Underweight (< 18.5)", "Insuffisance pondérale (< 18,5)"),
            ThresholdBand("bmi_norm", "bmi", "who_bmi_2000", ReferenceCategory.SCREENING_THRESHOLD, 18.5, 25.0, "kg/m²", UniversalStatus.FAVORABLE, "Normal range (18.5–24.9)", "Corpulence normale (18,5–24,9)"),
            ThresholdBand("bmi_over", "bmi", "who_bmi_2000", ReferenceCategory.SCREENING_THRESHOLD, 25.0, 30.0, "kg/m²", UniversalStatus.WATCH, "Overweight (25.0–29.9)", "Surpoids (25,0–29,9)"),
            ThresholdBand("bmi_ob1", "bmi", "who_bmi_2000", ReferenceCategory.SCREENING_THRESHOLD, 30.0, 35.0, "kg/m²", UniversalStatus.ABNORMAL, "Obesity Class I (30.0–34.9)", "Obésité classe I (30,0–34,9)"),
            ThresholdBand("bmi_ob2", "bmi", "who_bmi_2000", ReferenceCategory.SCREENING_THRESHOLD, 35.0, None, "kg/m²", UniversalStatus.CONCERNING, "Obesity Class II–III (>= 35.0)", "Obésité classe II–III (>= 35,0)"),
        ],
    ),
    ReferenceEntry(
        id="ashwell_whtr_2012",
        indicator_id="whtr",
        reference_type=ReferenceCategory.SCREENING_THRESHOLD,
        source_organization="NICE / Ashwell et al.",
        publication_title="Waist-to-height ratio is a better screening tool than waist circumference and BMI for adult cardiometabolic risk factors: systematic review and meta-analysis",
        authors="Ashwell M, Gunn P, Gibson S",
        publication_year=2012,
        doi="10.1111/j.1467-789X.2011.00952.x",
        pmid="22106927",
        url="https://doi.org/10.1111/j.1467-789X.2011.00952.x",
        evidence_level="Systematic Review & Meta-Analysis / NICE NG246",
        applicability_notes="Adults across sexes and ethnic groups; NICE classifies 0.40–0.49 healthy, 0.50–0.59 increased central adiposity, >= 0.60 high central adiposity.",
        thresholds=[
            ThresholdBand("whtr_low", "whtr", "ashwell_whtr_2012", ReferenceCategory.SCREENING_THRESHOLD, None, 0.40, "ratio", UniversalStatus.WATCH, "Low (< 0.40)", "Bas (< 0,40)"),
            ThresholdBand("whtr_fav", "whtr", "ashwell_whtr_2012", ReferenceCategory.SCREENING_THRESHOLD, 0.40, 0.50, "ratio", UniversalStatus.FAVORABLE, "Healthy central adiposity (0.40–0.49)", "Adiposité centrale favorable (0,40–0,49)"),
            ThresholdBand("whtr_inc", "whtr", "ashwell_whtr_2012", ReferenceCategory.SCREENING_THRESHOLD, 0.50, 0.60, "ratio", UniversalStatus.ABNORMAL, "Increased central adiposity (0.50–0.59)", "Adiposité centrale augmentée (0,50–0,59)"),
            ThresholdBand("whtr_high", "whtr", "ashwell_whtr_2012", ReferenceCategory.RISK_THRESHOLD, 0.60, None, "ratio", UniversalStatus.CONCERNING, "High central adiposity (>= 0.60)", "Adiposité centrale élevée (>= 0,60)"),
        ],
    ),
    ReferenceEntry(
        id="who_whr_2008",
        indicator_id="whr",
        reference_type=ReferenceCategory.RISK_THRESHOLD,
        source_organization="World Health Organization (WHO)",
        publication_title="Waist circumference and waist-hip ratio: report of a WHO expert consultation, Geneva, 8–11 December 2008",
        authors="WHO Expert Consultation",
        publication_year=2011,
        doi=None,
        pmid=None,
        url="https://iris.who.int/handle/10665/44583",
        evidence_level="International Expert Consultation",
        applicability_notes="Sex-specific metabolic complication risk thresholds: men >= 0.90, women >= 0.85; waist circumference cut-offs for Europid adults: men > 94/102 cm, women > 80/88 cm.",
        thresholds=[
            ThresholdBand("whr_m_fav", "whr", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, None, 0.90, "ratio", UniversalStatus.FAVORABLE, "Below WHO risk threshold (< 0.90, male)", "Sous le seuil de risque OMS (< 0,90, homme)", sex="male"),
            ThresholdBand("whr_m_abn", "whr", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, 0.90, None, "ratio", UniversalStatus.ABNORMAL, "Substantially increased metabolic risk (>= 0.90, male)", "Risque métabolique augmenté (>= 0,90, homme)", sex="male"),
            ThresholdBand("whr_f_fav", "whr", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, None, 0.85, "ratio", UniversalStatus.FAVORABLE, "Below WHO risk threshold (< 0.85, female)", "Sous le seuil de risque OMS (< 0,85, femme)", sex="female"),
            ThresholdBand("whr_f_abn", "whr", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, 0.85, None, "ratio", UniversalStatus.ABNORMAL, "Substantially increased metabolic risk (>= 0.85, female)", "Risque métabolique augmenté (>= 0,85, femme)", sex="female"),
            # Waist circumference direct thresholds (WHO Europid)
            ThresholdBand("wc_m_fav", "waist_circumference", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, None, 94.0, "cm", UniversalStatus.FAVORABLE, "Favorable waist (< 94 cm, Europid male)", "Tour de taille favorable (< 94 cm, homme)", sex="male", region="europe"),
            ThresholdBand("wc_m_watch", "waist_circumference", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, 94.0, 102.0, "cm", UniversalStatus.WATCH, "Increased risk (94–101.9 cm, male)", "Risque augmenté (94–101,9 cm, homme)", sex="male", region="europe"),
            ThresholdBand("wc_m_high", "waist_circumference", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, 102.0, None, "cm", UniversalStatus.CONCERNING, "Substantially increased risk (>= 102 cm, male)", "Risque nettement augmenté (>= 102 cm, homme)", sex="male", region="europe"),
            ThresholdBand("wc_f_fav", "waist_circumference", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, None, 80.0, "cm", UniversalStatus.FAVORABLE, "Favorable waist (< 80 cm, Europid female)", "Tour de taille favorable (< 80 cm, femme)", sex="female", region="europe"),
            ThresholdBand("wc_f_watch", "waist_circumference", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, 80.0, 88.0, "cm", UniversalStatus.WATCH, "Increased risk (80–87.9 cm, female)", "Risque augmenté (80–87,9 cm, femme)", sex="female", region="europe"),
            ThresholdBand("wc_f_high", "waist_circumference", "who_whr_2008", ReferenceCategory.RISK_THRESHOLD, 88.0, None, "cm", UniversalStatus.CONCERNING, "Substantially increased risk (>= 88 cm, female)", "Risque nettement augmenté (>= 88 cm, femme)", sex="female", region="europe"),
        ],
    ),
    ReferenceEntry(
        id="krakauer_absi_2012",
        indicator_id="absi",
        reference_type=ReferenceCategory.PROGNOSTIC_THRESHOLD,
        source_organization="PLoS ONE (Krakauer & Krakauer)",
        publication_title="A new body shape index predicts mortality hazard independently of body mass index",
        authors="Krakauer NY, Krakauer JC",
        publication_year=2012,
        doi="10.1371/journal.pone.0039504",
        pmid="22815707",
        url="https://doi.org/10.1371/journal.pone.0039504",
        evidence_level="Prospective Cohort Validation (NHANES)",
        applicability_notes="Raw ABSI has no single universal clinical cut-off independent of age/sex z-scores; tracked as research prognostic metric.",
        thresholds=[],
    ),
    ReferenceEntry(
        id="thomas_bri_2013",
        indicator_id="bri",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Obesity (Thomas et al.) / JAMA Netw Open (Zhang et al. 2024)",
        publication_title="Relationships between body roundness with body fat and visceral adipose tissue emerging from a new geometrical model",
        authors="Thomas DM, Bredlau C, Bosy-Westphal A, et al.",
        publication_year=2013,
        doi="10.1002/oby.20408",
        pmid="23519954",
        url="https://doi.org/10.1002/oby.20408",
        evidence_level="Validation Study / Cohort Meta-Analysis",
        applicability_notes="Observational research range ~3.4–5.4 associated with lower mortality in NHANES (Zhang et al. 2024); not an official diagnostic cut-off.",
        thresholds=[
            ThresholdBand("bri_low", "bri", "thomas_bri_2013", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, None, 3.4, "index", UniversalStatus.WATCH, "Low BRI (< 3.4, research observation)", "BRI bas (< 3,4, observation recherche)"),
            ThresholdBand("bri_opt", "bri", "thomas_bri_2013", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 3.4, 5.5, "index", UniversalStatus.FAVORABLE, "Research reference range (3.4–5.4)", "Intervalle de recherche (3,4–5,4)"),
            ThresholdBand("bri_elev", "bri", "thomas_bri_2013", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 5.5, 6.9, "index", UniversalStatus.ABNORMAL, "Elevated BRI (5.5–6.8)", "BRI élevé (5,5–6,8)"),
            ThresholdBand("bri_high", "bri", "thomas_bri_2013", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 6.9, None, "index", UniversalStatus.CONCERNING, "High BRI (>= 6.9)", "BRI très élevé (>= 6,9)"),
        ],
    ),
    ReferenceEntry(
        id="bergman_bai_2011",
        indicator_id="bai",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Obesity (Bergman et al.)",
        publication_title="A better index of body adiposity",
        authors="Bergman RN, Stefanovski D, Buchanan TA, et al.",
        publication_year=2011,
        doi="10.1038/oby.2011.38",
        pmid="21372804",
        url="https://doi.org/10.1038/oby.2011.38",
        evidence_level="Validation Study",
        applicability_notes="No consensus clinical thresholds exist for BAI; documented as an estimation surrogate only.",
        thresholds=[],
    ),
    ReferenceEntry(
        id="woolcott_rfm_2018",
        indicator_id="rfm",
        reference_type=ReferenceCategory.SCREENING_THRESHOLD,
        source_organization="Scientific Reports (Woolcott & Bergman)",
        publication_title="Relative fat mass (RFM) as a new estimator of whole-body fat percentage — A horizontal study in American adult individuals",
        authors="Woolcott OO, Bergman RN",
        publication_year=2018,
        doi="10.1038/s41598-018-29362-1",
        pmid="30030479",
        url="https://doi.org/10.1038/s41598-018-29362-1",
        evidence_level="Cross-Sectional DXA Validation (NHANES)",
        applicability_notes="Adults >= 20 y; Woolcott & Bergman (2020) obesity screening thresholds ~30% men, ~40% women.",
        thresholds=[
            ThresholdBand("rfm_m_fav", "rfm", "woolcott_rfm_2018", ReferenceCategory.SCREENING_THRESHOLD, 8.0, 25.0, "%", UniversalStatus.FAVORABLE, "Favorable RFM estimate (8–24.9%, male)", "RFM favorable (8–24,9%, homme)", sex="male"),
            ThresholdBand("rfm_m_watch", "rfm", "woolcott_rfm_2018", ReferenceCategory.SCREENING_THRESHOLD, 25.0, 30.0, "%", UniversalStatus.WATCH, "Elevated RFM estimate (25–29.9%, male)", "RFM modérément élevé (25–29,9%, homme)", sex="male"),
            ThresholdBand("rfm_m_abn", "rfm", "woolcott_rfm_2018", ReferenceCategory.SCREENING_THRESHOLD, 30.0, None, "%", UniversalStatus.ABNORMAL, "High adiposity RFM (>= 30%, male)", "Adiposité élevée RFM (>= 30%, homme)", sex="male"),
            ThresholdBand("rfm_f_fav", "rfm", "woolcott_rfm_2018", ReferenceCategory.SCREENING_THRESHOLD, 18.0, 35.0, "%", UniversalStatus.FAVORABLE, "Favorable RFM estimate (18–34.9%, female)", "RFM favorable (18–34,9%, femme)", sex="female"),
            ThresholdBand("rfm_f_watch", "rfm", "woolcott_rfm_2018", ReferenceCategory.SCREENING_THRESHOLD, 35.0, 40.0, "%", UniversalStatus.WATCH, "Elevated RFM estimate (35–39.9%, female)", "RFM modérément élevé (35–39,9%, femme)", sex="female"),
            ThresholdBand("rfm_f_abn", "rfm", "woolcott_rfm_2018", ReferenceCategory.SCREENING_THRESHOLD, 40.0, None, "%", UniversalStatus.ABNORMAL, "High adiposity RFM (>= 40%, female)", "Adiposité élevée RFM (>= 40%, femme)", sex="female"),
        ],
    ),
    ReferenceEntry(
        id="valdez_ci_1991",
        indicator_id="conicity_index",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Journal of Clinical Epidemiology",
        publication_title="A simple model-based index of abdominal adiposity",
        authors="Valdez R",
        publication_year=1991,
        doi="10.1016/0895-4356(91)90059-i",
        pmid="1890438",
        url="https://doi.org/10.1016/0895-4356(91)90059-i",
        evidence_level="Observational Research",
        applicability_notes="No universal clinical diagnostic thresholds; population-specific research metric.",
        thresholds=[],
    ),
    ReferenceEntry(
        id="guerrero_avi_2003",
        indicator_id="avi",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Archives of Medical Research",
        publication_title="Abdominal volume index. An anthropometry-based index for estimation of obesity is strongly related to impaired glucose tolerance and type 2 diabetes mellitus",
        authors="Guerrero-Romero F, Rodríguez-Morán M",
        publication_year=2003,
        doi="10.1016/S0188-4409(03)00073-0",
        pmid="14602511",
        url="https://doi.org/10.1016/S0188-4409(03)00073-0",
        evidence_level="Observational Study",
        applicability_notes="No universal clinical thresholds; track longitudinally.",
        thresholds=[],
    ),
    ReferenceEntry(
        id="park_wwi_2018",
        indicator_id="wwi",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Scientific Reports",
        publication_title="A novel adiposity index as an integrated predictor of cardiometabolic disease morbidity and mortality",
        authors="Park Y, Kim NH, Kwon TY, Kim SG",
        publication_year=2018,
        doi="10.1038/s41598-018-35073-4",
        pmid="30425288",
        url="https://doi.org/10.1038/s41598-018-35073-4",
        evidence_level="Prospective Cohort Study",
        applicability_notes="Emerging anthropometric index; no consensus clinical diagnostic thresholds.",
        thresholds=[],
    ),
    ReferenceEntry(
        id="schutz_fmi_ffmi_2002",
        indicator_id="fmi",
        reference_type=ReferenceCategory.POPULATION_REFERENCE_INTERVAL,
        source_organization="International Journal of Obesity / GLIM Consensus (2019)",
        publication_title="Fat-free mass index and fat mass index percentiles in Caucasians aged 18–98 y",
        authors="Schutz Y, Kyle UU, Pichard C",
        publication_year=2002,
        doi="10.1038/sj.ijo.0802037",
        pmid="12080449",
        url="https://doi.org/10.1038/sj.ijo.0802037",
        evidence_level="European Reference Population Study / GLIM Consensus",
        applicability_notes="Caucasian European adult reference ranges (BIA-calibrated in Schutz et al.; Kelly et al. 2009 provides NHANES DXA FMI ranges). GLIM low FFMI cut-offs: < 17 kg/m² (men), < 15 kg/m² (women).",
        thresholds=[
            # FMI (Kelly/Schutz reference intervals)
            ThresholdBand("fmi_m_low", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, None, 3.0, "kg/m²", UniversalStatus.WATCH, "Low fat mass index (< 3.0, male)", "FMI bas (< 3,0, homme)", sex="male"),
            ThresholdBand("fmi_m_fav", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 3.0, 6.0, "kg/m²", UniversalStatus.FAVORABLE, "Normal FMI range (3.0–5.9, male)", "FMI normal (3,0–5,9, homme)", sex="male"),
            ThresholdBand("fmi_m_watch", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 6.0, 9.0, "kg/m²", UniversalStatus.WATCH, "Excess fat FMI (6.0–8.9, male)", "Excès de masse grasse FMI (6,0–8,9, homme)", sex="male"),
            ThresholdBand("fmi_m_high", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.RISK_THRESHOLD, 9.0, None, "kg/m²", UniversalStatus.ABNORMAL, "High adiposity FMI (>= 9.0, male)", "Adiposité élevée FMI (>= 9,0, homme)", sex="male"),
            ThresholdBand("fmi_f_low", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, None, 5.0, "kg/m²", UniversalStatus.WATCH, "Low fat mass index (< 5.0, female)", "FMI bas (< 5,0, femme)", sex="female"),
            ThresholdBand("fmi_f_fav", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 5.0, 9.0, "kg/m²", UniversalStatus.FAVORABLE, "Normal FMI range (5.0–8.9, female)", "FMI normal (5,0–8,9, femme)", sex="female"),
            ThresholdBand("fmi_f_watch", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 9.0, 13.0, "kg/m²", UniversalStatus.WATCH, "Excess fat FMI (9.0–12.9, female)", "Excès de masse grasse FMI (9,0–12,9, femme)", sex="female"),
            ThresholdBand("fmi_f_high", "fmi", "schutz_fmi_ffmi_2002", ReferenceCategory.RISK_THRESHOLD, 13.0, None, "kg/m²", UniversalStatus.ABNORMAL, "High adiposity FMI (>= 13.0, female)", "Adiposité élevée FMI (>= 13,0, femme)", sex="female"),
            # FFMI (GLIM malnutrition low-FFMI cut-offs)
            ThresholdBand("ffmi_m_low", "ffmi", "schutz_fmi_ffmi_2002", ReferenceCategory.DIAGNOSTIC_THRESHOLD, None, 17.0, "kg/m²", UniversalStatus.ABNORMAL, "Low FFMI (< 17.0 kg/m², GLIM male cut-off)", "FFMI bas (< 17,0 kg/m², seuil GLIM homme)", sex="male"),
            ThresholdBand("ffmi_m_fav", "ffmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 17.0, None, "kg/m²", UniversalStatus.FAVORABLE, "Preserved FFMI (>= 17.0 kg/m², male)", "FFMI préservé (>= 17,0 kg/m², homme)", sex="male"),
            ThresholdBand("ffmi_f_low", "ffmi", "schutz_fmi_ffmi_2002", ReferenceCategory.DIAGNOSTIC_THRESHOLD, None, 15.0, "kg/m²", UniversalStatus.ABNORMAL, "Low FFMI (< 15.0 kg/m², GLIM female cut-off)", "FFMI bas (< 15,0 kg/m², seuil GLIM femme)", sex="female"),
            ThresholdBand("ffmi_f_fav", "ffmi", "schutz_fmi_ffmi_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 15.0, None, "kg/m²", UniversalStatus.FAVORABLE, "Preserved FFMI (>= 15.0 kg/m², female)", "FFMI préservé (>= 15,0 kg/m², femme)", sex="female"),
        ],
    ),
    ReferenceEntry(
        id="ewgsop2_2019",
        indicator_id="almi",
        reference_type=ReferenceCategory.DIAGNOSTIC_THRESHOLD,
        source_organization="EWGSOP2 (European Working Group on Sarcopenia in Older People)",
        publication_title="Sarcopenia: revised European consensus on definition and diagnosis",
        authors="Cruz-Jentoft AJ, Bahat G, Bauer J, et al.",
        publication_year=2019,
        doi="10.1093/ageing/afy169",
        pmid="30312372",
        url="https://doi.org/10.1093/ageing/afy169",
        evidence_level="European Consensus Guideline",
        applicability_notes="DXA-calibrated ALMI cut-offs for low muscle quantity: < 7.0 kg/m² (men), < 5.5 kg/m² (women).",
        thresholds=[
            ThresholdBand("almi_m_low", "almi", "ewgsop2_2019", ReferenceCategory.DIAGNOSTIC_THRESHOLD, None, 7.0, "kg/m²", UniversalStatus.ABNORMAL, "Low appendicular muscle quantity (< 7.0, male)", "Quantité musculaire appendiculaire basse (< 7,0, homme)", sex="male"),
            ThresholdBand("almi_m_fav", "almi", "ewgsop2_2019", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 7.0, None, "kg/m²", UniversalStatus.FAVORABLE, "Preserved ALMI (>= 7.0, male)", "ALMI préservé (>= 7,0, homme)", sex="male"),
            ThresholdBand("almi_f_low", "almi", "ewgsop2_2019", ReferenceCategory.DIAGNOSTIC_THRESHOLD, None, 5.5, "kg/m²", UniversalStatus.ABNORMAL, "Low appendicular muscle quantity (< 5.5, female)", "Quantité musculaire appendiculaire basse (< 5,5, femme)", sex="female"),
            ThresholdBand("almi_f_fav", "almi", "ewgsop2_2019", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 5.5, None, "kg/m²", UniversalStatus.FAVORABLE, "Preserved ALMI (>= 5.5, female)", "ALMI préservé (>= 5,5, femme)", sex="female"),
        ],
    ),
    ReferenceEntry(
        id="janssen_smi_2004",
        indicator_id="smi_height",
        reference_type=ReferenceCategory.POPULATION_REFERENCE_INTERVAL,
        source_organization="American Journal of Epidemiology (Janssen et al.)",
        publication_title="Skeletal muscle cutpoints associated with elevated physical disability risk in older men and women",
        authors="Janssen I, Baumgartner RN, Ross R, Rosenberg IH, Roubenoff R",
        publication_year=2004,
        doi="10.1093/aje/kwh058",
        pmid="14769646",
        url="https://doi.org/10.1093/aje/kwh058",
        evidence_level="Epidemiological Cohort Study (BIA)",
        applicability_notes="BIA-derived SMM/height² cut-points in older adults; moderate/severe low muscle mass < 10.75 (men) / < 6.75 (women) kg/m².",
        thresholds=[
            ThresholdBand("smih_m_low", "smi_height", "janssen_smi_2004", ReferenceCategory.RISK_THRESHOLD, None, 8.51, "kg/m²", UniversalStatus.ABNORMAL, "Markedly low SMM/h² (< 8.51, male)", "SMM/h² nettement bas (< 8,51, homme)", sex="male"),
            ThresholdBand("smih_m_watch", "smi_height", "janssen_smi_2004", ReferenceCategory.RISK_THRESHOLD, 8.51, 10.76, "kg/m²", UniversalStatus.WATCH, "Moderately low SMM/h² (8.51–10.75, male)", "SMM/h² modérément bas (8,51–10,75, homme)", sex="male"),
            ThresholdBand("smih_m_fav", "smi_height", "janssen_smi_2004", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 10.76, None, "kg/m²", UniversalStatus.FAVORABLE, "Normal SMM/h² (>= 10.76, male)", "SMM/h² normal (>= 10,76, homme)", sex="male"),
            ThresholdBand("smih_f_low", "smi_height", "janssen_smi_2004", ReferenceCategory.RISK_THRESHOLD, None, 5.76, "kg/m²", UniversalStatus.ABNORMAL, "Markedly low SMM/h² (< 5.76, female)", "SMM/h² nettement bas (< 5,76, femme)", sex="female"),
            ThresholdBand("smih_f_watch", "smi_height", "janssen_smi_2004", ReferenceCategory.RISK_THRESHOLD, 5.76, 6.76, "kg/m²", UniversalStatus.WATCH, "Moderately low SMM/h² (5.76–6.75, female)", "SMM/h² modérément bas (5,76–6,75, femme)", sex="female"),
            ThresholdBand("smih_f_fav", "smi_height", "janssen_smi_2004", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 6.76, None, "kg/m²", UniversalStatus.FAVORABLE, "Normal SMM/h² (>= 6.76, female)", "SMM/h² normal (>= 6,76, femme)", sex="female"),
        ],
    ),
    ReferenceEntry(
        id="janssen_smi_pct_2002",
        indicator_id="smi_pct",
        reference_type=ReferenceCategory.POPULATION_REFERENCE_INTERVAL,
        source_organization="Journal of the American Geriatrics Society",
        publication_title="Low relative skeletal muscle mass (sarcopenia) in older persons is associated with functional impairment and physical disability",
        authors="Janssen I, Heymsfield SB, Ross R",
        publication_year=2002,
        doi="10.1046/j.1532-5415.2002.50216.x",
        pmid="12028177",
        url="https://doi.org/10.1046/j.1532-5415.2002.50216.x",
        evidence_level="Epidemiological Cohort Study (NHANES III BIA)",
        applicability_notes="Young-adult reference mean: Class I sarcopenia < 37% men / < 28% women; Class II < 31% men / < 22% women.",
        thresholds=[
            ThresholdBand("smip_m_abn", "smi_pct", "janssen_smi_pct_2002", ReferenceCategory.RISK_THRESHOLD, None, 31.0, "%", UniversalStatus.ABNORMAL, "Low relative SMM (< 31%, male)", "SMM relative basse (< 31%, homme)", sex="male"),
            ThresholdBand("smip_m_watch", "smi_pct", "janssen_smi_pct_2002", ReferenceCategory.RISK_THRESHOLD, 31.0, 37.0, "%", UniversalStatus.WATCH, "Borderline relative SMM (31–36.9%, male)", "SMM relative limite (31–36,9%, homme)", sex="male"),
            ThresholdBand("smip_m_fav", "smi_pct", "janssen_smi_pct_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 37.0, None, "%", UniversalStatus.FAVORABLE, "Normal relative SMM (>= 37%, male)", "SMM relative normale (>= 37%, homme)", sex="male"),
            ThresholdBand("smip_f_abn", "smi_pct", "janssen_smi_pct_2002", ReferenceCategory.RISK_THRESHOLD, None, 22.0, "%", UniversalStatus.ABNORMAL, "Low relative SMM (< 22%, female)", "SMM relative basse (< 22%, femme)", sex="female"),
            ThresholdBand("smip_f_watch", "smi_pct", "janssen_smi_pct_2002", ReferenceCategory.RISK_THRESHOLD, 22.0, 28.0, "%", UniversalStatus.WATCH, "Borderline relative SMM (22–27.9%, female)", "SMM relative limite (22–27,9%, femme)", sex="female"),
            ThresholdBand("smip_f_fav", "smi_pct", "janssen_smi_pct_2002", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 28.0, None, "%", UniversalStatus.FAVORABLE, "Normal relative SMM (>= 28%, female)", "SMM relative normale (>= 28%, femme)", sex="female"),
        ],
    ),
    ReferenceEntry(
        id="ada_glycemic_2025",
        indicator_id="hba1c",
        reference_type=ReferenceCategory.DIAGNOSTIC_THRESHOLD,
        source_organization="American Diabetes Association (ADA) / WHO",
        publication_title="Standards of Care in Diabetes — Classification and Diagnosis of Diabetes",
        authors="American Diabetes Association Professional Practice Committee",
        publication_year=2025,
        doi="10.2337/dc25-S002",
        pmid=None,
        url="https://diabetesjournals.org/care",
        evidence_level="International Clinical Practice Guideline",
        applicability_notes="Diagnostic thresholds require confirmation by repeat laboratory testing unless clear symptoms/crisis exist.",
        thresholds=[
            # HbA1c (%)
            ThresholdBand("hba1c_fav", "hba1c", "ada_glycemic_2025", ReferenceCategory.DIAGNOSTIC_THRESHOLD, None, 5.7, "%", UniversalStatus.FAVORABLE, "Normal HbA1c (< 5.7%)", "HbA1c normale (< 5,7 %)"),
            ThresholdBand("hba1c_pre", "hba1c", "ada_glycemic_2025", ReferenceCategory.SCREENING_THRESHOLD, 5.7, 6.5, "%", UniversalStatus.WATCH, "Prediabetes range (5.7–6.4%)", "Plage de prédiabète (5,7–6,4 %)"),
            ThresholdBand("hba1c_abn", "hba1c", "ada_glycemic_2025", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 6.5, 9.0, "%", UniversalStatus.CONCERNING, "Diabetes diagnostic range (>= 6.5%)", "Seuil diagnostique diabète (>= 6,5 %)"),
            ThresholdBand("hba1c_high", "hba1c", "ada_glycemic_2025", ReferenceCategory.RISK_THRESHOLD, 9.0, None, "%", UniversalStatus.CONCERNING, "Markedly elevated HbA1c (>= 9.0%)", "HbA1c très élevée (>= 9,0 %)"),
            # Fasting glucose (mmol/L)
            ThresholdBand("fpg_hypo", "fasting_glucose", "ada_glycemic_2025", ReferenceCategory.RISK_THRESHOLD, None, 3.9, "mmol/L", UniversalStatus.CONCERNING, "Low fasting glucose (< 3.9 mmol/L)", "Glycémie à jeun basse (< 3,9 mmol/L)"),
            ThresholdBand("fpg_fav", "fasting_glucose", "ada_glycemic_2025", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 3.9, 5.6, "mmol/L", UniversalStatus.FAVORABLE, "Normal fasting glucose (3.9–5.5 mmol/L)", "Glycémie à jeun normale (3,9–5,5 mmol/L)"),
            ThresholdBand("fpg_ifg", "fasting_glucose", "ada_glycemic_2025", ReferenceCategory.SCREENING_THRESHOLD, 5.6, 7.0, "mmol/L", UniversalStatus.WATCH, "Impaired fasting glucose (5.6–6.9 mmol/L)", "Hyperglycémie modérée à jeun (5,6–6,9 mmol/L)"),
            ThresholdBand("fpg_dm", "fasting_glucose", "ada_glycemic_2025", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 7.0, 13.9, "mmol/L", UniversalStatus.CONCERNING, "Diabetes threshold range (>= 7.0 mmol/L)", "Seuil diabète (>= 7,0 mmol/L)"),
            ThresholdBand("fpg_urg", "fasting_glucose", "ada_glycemic_2025", ReferenceCategory.RISK_THRESHOLD, 13.9, None, "mmol/L", UniversalStatus.URGENT, "Severe hyperglycemia (>= 13.9 mmol/L / 250 mg/dL)", "Hyperglycémie sévère (>= 13,9 mmol/L)"),
        ],
    ),
    ReferenceEntry(
        id="matthews_homair_1985",
        indicator_id="homa_ir",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Diabetologia (Matthews et al.)",
        publication_title="Homeostasis model assessment: insulin resistance and beta-cell function from fasting plasma glucose and insulin concentrations in man",
        authors="Matthews DR, Hosker JP, Rudenski AS, Naylor BA, Treacher DF, Turner RC",
        publication_year=1985,
        doi="10.1007/BF00280883",
        pmid="3899825",
        url="https://doi.org/10.1007/BF00280883",
        evidence_level="Foundational Metabolic Model",
        applicability_notes="Cut-offs vary by insulin assay and cohort; < 2.0 generally favorable, 2.0–2.5 borderline/watch, >= 2.5 elevated surrogate insulin resistance.",
        thresholds=[
            ThresholdBand("homa_fav", "homa_ir", "matthews_homair_1985", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, None, 2.0, "index", UniversalStatus.FAVORABLE, "Favorable surrogate insulin sensitivity (< 2.0)", "Sensibilité à l'insuline favorable (< 2,0)"),
            ThresholdBand("homa_watch", "homa_ir", "matthews_homair_1985", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 2.0, 2.5, "index", UniversalStatus.WATCH, "Borderline HOMA-IR (2.0–2.49)", "HOMA-IR limite (2,0–2,49)"),
            ThresholdBand("homa_abn", "homa_ir", "matthews_homair_1985", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 2.5, None, "index", UniversalStatus.ABNORMAL, "Elevated surrogate insulin resistance (>= 2.5)", "Insulinorésistance indirecte élevée (>= 2,5)"),
        ],
    ),
    ReferenceEntry(
        id="katz_quicki_2000",
        indicator_id="quicki",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Journal of Clinical Endocrinology & Metabolism",
        publication_title="Quantitative insulin sensitivity check index: a simple, accurate method for assessing insulin sensitivity in humans",
        authors="Katz A, Nambi SS, Mather K, et al.",
        publication_year=2000,
        doi="10.1210/jcem.85.7.6661",
        pmid="10902785",
        url="https://doi.org/10.1210/jcem.85.7.6661",
        evidence_level="Clamp Validation Study",
        applicability_notes="Lower QUICKI reflects lower insulin sensitivity (< 0.339 commonly used research threshold).",
        thresholds=[
            ThresholdBand("quicki_abn", "quicki", "katz_quicki_2000", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, None, 0.339, "index", UniversalStatus.ABNORMAL, "Reduced surrogate sensitivity (< 0.339)", "Sensibilité réduite (< 0,339)"),
            ThresholdBand("quicki_fav", "quicki", "katz_quicki_2000", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 0.339, None, "index", UniversalStatus.FAVORABLE, "Favorable surrogate sensitivity (>= 0.339)", "Sensibilité favorable (>= 0,339)"),
        ],
    ),
    ReferenceEntry(
        id="simental_tyg_2008",
        indicator_id="tyg",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Metabolic Syndrome and Related Disorders",
        publication_title="The product of fasting glucose and triglycerides as surrogate for identifying insulin resistance in apparently healthy subjects",
        authors="Simental-Mendía LE, Rodríguez-Morán M, Guerrero-Romero F",
        publication_year=2008,
        doi="10.1089/met.2008.0034",
        pmid="19067533",
        url="https://doi.org/10.1089/met.2008.0034",
        evidence_level="Validation Study",
        applicability_notes="Research threshold ~8.5–8.8 across adult cohorts; varies by sex and ethnicity.",
        thresholds=[
            ThresholdBand("tyg_fav", "tyg", "simental_tyg_2008", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, None, 8.5, "index", UniversalStatus.FAVORABLE, "Favorable TyG (< 8.5)", "TyG favorable (< 8,5)"),
            ThresholdBand("tyg_watch", "tyg", "simental_tyg_2008", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 8.5, 8.8, "index", UniversalStatus.WATCH, "Borderline TyG (8.5–8.79)", "TyG limite (8,5–8,79)"),
            ThresholdBand("tyg_abn", "tyg", "simental_tyg_2008", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 8.8, None, "index", UniversalStatus.ABNORMAL, "Elevated TyG (>= 8.8)", "TyG élevé (>= 8,8)"),
        ],
    ),
    ReferenceEntry(
        id="amato_vai_2010",
        indicator_id="vai",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Diabetes Care (Amato et al.)",
        publication_title="Visceral Adiposity Index: a reliable indicator of visceral fat function associated with cardiometabolic risk",
        authors="Amato MC, Giordano C, Galia M, et al.",
        publication_year=2010,
        doi="10.2337/dc09-1825",
        pmid="20067971",
        url="https://doi.org/10.2337/dc09-1825",
        evidence_level="Observational Validation Study",
        applicability_notes="Age-stratified cut-offs proposed by Amato et al. (2011) range ~1.92–2.52 in Caucasian adults; conservative watch band starts at 2.0.",
        thresholds=[
            ThresholdBand("vai_fav", "vai", "amato_vai_2010", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, None, 2.0, "index", UniversalStatus.FAVORABLE, "Favorable VAI (< 2.0)", "VAI favorable (< 2,0)"),
            ThresholdBand("vai_watch", "vai", "amato_vai_2010", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 2.0, 2.52, "index", UniversalStatus.WATCH, "Borderline VAI (2.0–2.51)", "VAI limite (2,0–2,51)"),
            ThresholdBand("vai_abn", "vai", "amato_vai_2010", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 2.52, None, "index", UniversalStatus.ABNORMAL, "Elevated VAI (>= 2.52)", "VAI élevé (>= 2,52)"),
        ],
    ),
    ReferenceEntry(
        id="kahn_lap_2005",
        indicator_id="lap",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="BMC Cardiovascular Disorders (Kahn HS)",
        publication_title="The 'lipid accumulation product' performs better than the body mass index for recognizing cardiovascular risk: a population-based comparison",
        authors="Kahn HS",
        publication_year=2005,
        doi="10.1186/1471-2261-5-26",
        pmid="16150143",
        url="https://doi.org/10.1186/1471-2261-5-26",
        evidence_level="Cross-Sectional Cohort Study (NHANES III)",
        applicability_notes="No single universal clinical diagnostic threshold; sex/age percentiles vary across populations.",
        thresholds=[],
    ),
    ReferenceEntry(
        id="esc_eas_lipids_2019",
        indicator_id="non_hdl_cholesterol",
        reference_type=ReferenceCategory.RISK_THRESHOLD,
        source_organization="European Society of Cardiology (ESC) / European Atherosclerosis Society (EAS)",
        publication_title="2019 ESC/EAS Guidelines for the management of dyslipidaemias: lipid modification to reduce cardiovascular risk",
        authors="Mach F, Baigent C, Catapano AL, et al.",
        publication_year=2020,
        doi="10.1093/eurheartj/ehz455",
        pmid="31504418",
        url="https://doi.org/10.1093/eurheartj/ehz455",
        evidence_level="European Clinical Practice Guideline",
        applicability_notes="Individual lipid targets depend on overall cardiovascular risk category; thresholds below reflect general low-to-moderate risk screening thresholds.",
        thresholds=[
            # Non-HDL-C (mmol/L)
            ThresholdBand("nonhdl_fav", "non_hdl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, None, 3.4, "mmol/L", UniversalStatus.FAVORABLE, "Favorable Non-HDL-C (< 3.4 mmol/L)", "Non-HDL-C favorable (< 3,4 mmol/L)"),
            ThresholdBand("nonhdl_watch", "non_hdl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 3.4, 4.1, "mmol/L", UniversalStatus.WATCH, "Borderline Non-HDL-C (3.4–4.09 mmol/L)", "Non-HDL-C limite (3,4–4,09 mmol/L)"),
            ThresholdBand("nonhdl_abn", "non_hdl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 4.1, None, "mmol/L", UniversalStatus.ABNORMAL, "Elevated Non-HDL-C (>= 4.1 mmol/L)", "Non-HDL-C élevé (>= 4,1 mmol/L)"),
            # LDL-C (mmol/L)
            ThresholdBand("ldl_fav", "ldl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, None, 3.0, "mmol/L", UniversalStatus.FAVORABLE, "Low-risk ESC reference (< 3.0 mmol/L)", "Référence ESC risque faible (< 3,0 mmol/L)"),
            ThresholdBand("ldl_watch", "ldl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 3.0, 4.9, "mmol/L", UniversalStatus.WATCH, "Elevated LDL-C (3.0–4.89 mmol/L)", "LDL-C élevé (3,0–4,89 mmol/L)"),
            ThresholdBand("ldl_high", "ldl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 4.9, None, "mmol/L", UniversalStatus.CONCERNING, "Markedly elevated LDL-C (>= 4.9 mmol/L)", "LDL-C très élevé (>= 4,9 mmol/L)"),
            # Triglycerides (mmol/L)
            ThresholdBand("tg_fav", "triglycerides", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, None, 1.7, "mmol/L", UniversalStatus.FAVORABLE, "Favorable fasting TG (< 1.7 mmol/L)", "TG à jeun favorables (< 1,7 mmol/L)"),
            ThresholdBand("tg_watch", "triglycerides", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 1.7, 2.3, "mmol/L", UniversalStatus.WATCH, "Borderline elevated TG (1.7–2.29 mmol/L)", "TG limites (1,7–2,29 mmol/L)"),
            ThresholdBand("tg_abn", "triglycerides", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 2.3, 5.6, "mmol/L", UniversalStatus.ABNORMAL, "Elevated TG (2.3–5.59 mmol/L)", "TG élevés (2,3–5,59 mmol/L)"),
            ThresholdBand("tg_sev", "triglycerides", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 5.6, 10.0, "mmol/L", UniversalStatus.CONCERNING, "High TG (5.6–9.99 mmol/L)", "Hypertriglycéridémie importante (5,6–9,99 mmol/L)"),
            ThresholdBand("tg_urg", "triglycerides", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 10.0, None, "mmol/L", UniversalStatus.URGENT, "Severe hypertriglyceridemia (>= 10.0 mmol/L; pancreatitis risk)", "Hypertriglycéridémie sévère (>= 10,0 mmol/L)"),
            # HDL-C (mmol/L) sex-specific
            ThresholdBand("hdl_m_low", "hdl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, None, 1.0, "mmol/L", UniversalStatus.ABNORMAL, "Low HDL-C (< 1.0 mmol/L, male)", "HDL-C bas (< 1,0 mmol/L, homme)", sex="male"),
            ThresholdBand("hdl_m_fav", "hdl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 1.0, None, "mmol/L", UniversalStatus.FAVORABLE, "Favorable HDL-C (>= 1.0 mmol/L, male)", "HDL-C favorable (>= 1,0 mmol/L, homme)", sex="male"),
            ThresholdBand("hdl_f_low", "hdl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, None, 1.2, "mmol/L", UniversalStatus.ABNORMAL, "Low HDL-C (< 1.2 mmol/L, female)", "HDL-C bas (< 1,2 mmol/L, femme)", sex="female"),
            ThresholdBand("hdl_f_fav", "hdl_cholesterol", "esc_eas_lipids_2019", ReferenceCategory.RISK_THRESHOLD, 1.2, None, "mmol/L", UniversalStatus.FAVORABLE, "Favorable HDL-C (>= 1.2 mmol/L, female)", "HDL-C favorable (>= 1,2 mmol/L, femme)", sex="female"),
        ],
    ),
    ReferenceEntry(
        id="mclaughlin_tghdl_2003",
        indicator_id="tg_hdl_ratio",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Annals of Internal Medicine",
        publication_title="Use of metabolic markers to identify overweight individuals who are insulin resistant",
        authors="McLaughlin T, Abbasi F, Cheal K, Chu J, Lamendola C, Reaven G",
        publication_year=2003,
        doi="10.7326/0003-4819-139-10-200311180-00007",
        pmid="14623617",
        url="https://doi.org/10.7326/0003-4819-139-10-200311180-00007",
        evidence_level="Observational Study",
        applicability_notes="Molar TG/HDL threshold ~1.3–1.5 mmol/L/mmol/L (≈ 3.0–3.5 mg/dL/mg/dL); ethnicity-sensitive.",
        thresholds=[
            ThresholdBand("tghdl_fav", "tg_hdl_ratio", "mclaughlin_tghdl_2003", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, None, 1.3, "molar ratio", UniversalStatus.FAVORABLE, "Favorable molar TG/HDL (< 1.3)", "Rapport TG/HDL molaire favorable (< 1,3)"),
            ThresholdBand("tghdl_watch", "tg_hdl_ratio", "mclaughlin_tghdl_2003", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 1.3, 1.7, "molar ratio", UniversalStatus.WATCH, "Borderline molar TG/HDL (1.3–1.69)", "Rapport TG/HDL limite (1,3–1,69)"),
            ThresholdBand("tghdl_abn", "tg_hdl_ratio", "mclaughlin_tghdl_2003", ReferenceCategory.RESEARCH_OPTIMAL_RANGE, 1.7, None, "molar ratio", UniversalStatus.ABNORMAL, "Elevated molar TG/HDL (>= 1.7)", "Rapport TG/HDL élevé (>= 1,7)"),
        ],
    ),
    ReferenceEntry(
        id="psc_lipids_2007",
        indicator_id="tc_hdl_ratio",
        reference_type=ReferenceCategory.RISK_THRESHOLD,
        source_organization="The Lancet (Prospective Studies Collaboration)",
        publication_title="Blood cholesterol and vascular mortality by age, sex, and blood pressure: a meta-analysis of individual data from 61 prospective studies",
        authors="Lewington S, Whitlock G, Clarke R, et al.",
        publication_year=2007,
        doi="10.1016/S0140-6736(07)61778-4",
        pmid="18061058",
        url="https://doi.org/10.1016/S0140-6736(07)61778-4",
        evidence_level="Individual-Participant Meta-Analysis",
        applicability_notes="General screening orientation; interpret alongside absolute LDL-C, Non-HDL-C, and ApoB.",
        thresholds=[
            ThresholdBand("tchdl_fav", "tc_hdl_ratio", "psc_lipids_2007", ReferenceCategory.RISK_THRESHOLD, None, 4.0, "ratio", UniversalStatus.FAVORABLE, "Favorable TC/HDL (< 4.0)", "Rapport CT/HDL favorable (< 4,0)"),
            ThresholdBand("tchdl_watch", "tc_hdl_ratio", "psc_lipids_2007", ReferenceCategory.RISK_THRESHOLD, 4.0, 5.0, "ratio", UniversalStatus.WATCH, "Borderline TC/HDL (4.0–4.99)", "Rapport CT/HDL limite (4,0–4,99)"),
            ThresholdBand("tchdl_abn", "tc_hdl_ratio", "psc_lipids_2007", ReferenceCategory.RISK_THRESHOLD, 5.0, None, "ratio", UniversalStatus.ABNORMAL, "Elevated TC/HDL (>= 5.0)", "Rapport CT/HDL élevé (>= 5,0)"),
        ],
    ),
    ReferenceEntry(
        id="esc_bp_2024",
        indicator_id="systolic_bp",
        reference_type=ReferenceCategory.DIAGNOSTIC_THRESHOLD,
        source_organization="European Society of Cardiology (ESC)",
        publication_title="2024 ESC Guidelines for the management of elevated blood pressure and hypertension",
        authors="McEvoy JW, McCarthy CP, Bruno RM, et al.",
        publication_year=2024,
        doi="10.1093/eurheartj/ehae178",
        pmid="39210715",
        url="https://doi.org/10.1093/eurheartj/ehae178",
        evidence_level="European Clinical Practice Guideline",
        applicability_notes="2024 ESC office BP categories: Non-elevated <120/70, Elevated 120–139/70–89, Hypertension >=140/90 mmHg. Urgent hypertensive crisis >=180/120 mmHg.",
        thresholds=[
            ThresholdBand("sbp_fav", "systolic_bp", "esc_bp_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 90.0, 120.0, "mmHg", UniversalStatus.FAVORABLE, "Non-elevated SBP (< 120 mmHg)", "PAS non élevée (< 120 mmHg)"),
            ThresholdBand("sbp_elev", "systolic_bp", "esc_bp_2024", ReferenceCategory.SCREENING_THRESHOLD, 120.0, 140.0, "mmHg", UniversalStatus.WATCH, "Elevated SBP (120–139 mmHg)", "PAS élevée (120–139 mmHg)"),
            ThresholdBand("sbp_htn", "systolic_bp", "esc_bp_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 140.0, 180.0, "mmHg", UniversalStatus.CONCERNING, "Hypertension range SBP (140–179 mmHg)", "Plage d'hypertension PAS (140–179 mmHg)"),
            ThresholdBand("sbp_urg", "systolic_bp", "esc_bp_2024", ReferenceCategory.RISK_THRESHOLD, 180.0, None, "mmHg", UniversalStatus.URGENT, "Hypertensive crisis threshold (>= 180 mmHg)", "Seuil de crise hypertensive (>= 180 mmHg)"),
            ThresholdBand("dbp_fav", "diastolic_bp", "esc_bp_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 50.0, 70.0, "mmHg", UniversalStatus.FAVORABLE, "Non-elevated DBP (< 70 mmHg)", "PAD non élevée (< 70 mmHg)"),
            ThresholdBand("dbp_elev", "diastolic_bp", "esc_bp_2024", ReferenceCategory.SCREENING_THRESHOLD, 70.0, 90.0, "mmHg", UniversalStatus.WATCH, "Elevated DBP (70–89 mmHg)", "PAD élevée (70–89 mmHg)"),
            ThresholdBand("dbp_htn", "diastolic_bp", "esc_bp_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 90.0, 120.0, "mmHg", UniversalStatus.CONCERNING, "Hypertension range DBP (90–119 mmHg)", "Plage d'hypertension PAD (90–119 mmHg)"),
            ThresholdBand("dbp_urg", "diastolic_bp", "esc_bp_2024", ReferenceCategory.RISK_THRESHOLD, 120.0, None, "mmHg", UniversalStatus.URGENT, "Hypertensive crisis threshold (>= 120 mmHg)", "Seuil de crise hypertensive (>= 120 mmHg)"),
            ThresholdBand("pp_fav", "pulse_pressure", "esc_bp_2024", ReferenceCategory.RISK_THRESHOLD, 25.0, 60.0, "mmHg", UniversalStatus.FAVORABLE, "Normal pulse pressure (< 60 mmHg)", "Pression pulsée normale (< 60 mmHg)"),
            ThresholdBand("pp_abn", "pulse_pressure", "esc_bp_2024", ReferenceCategory.RISK_THRESHOLD, 60.0, None, "mmHg", UniversalStatus.ABNORMAL, "Widened pulse pressure (>= 60 mmHg)", "Pression pulsée élargie (>= 60 mmHg)"),
        ],
    ),
    ReferenceEntry(
        id="meaney_map_2000",
        indicator_id="map_estimate",
        reference_type=ReferenceCategory.POPULATION_REFERENCE_INTERVAL,
        source_organization="Heart (Meaney et al.)",
        publication_title="Formula and nomogram for the sphygmomanometric calculation of the mean arterial pressure",
        authors="Meaney E, Alva F, Moguel R, Meaney A, Alva J, Webel R",
        publication_year=2000,
        doi="10.1136/heart.84.1.64",
        pmid="10862592",
        url="https://doi.org/10.1136/heart.84.1.64",
        evidence_level="Physiological Reference",
        applicability_notes="Approximate physiological adult resting MAP ~70–100 mmHg; clinical BP classification relies on SBP/DBP.",
        thresholds=[
            ThresholdBand("map_low", "map_estimate", "meaney_map_2000", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, None, 70.0, "mmHg", UniversalStatus.WATCH, "Low estimated MAP (< 70 mmHg)", "PAM estimée basse (< 70 mmHg)"),
            ThresholdBand("map_fav", "map_estimate", "meaney_map_2000", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 70.0, 100.0, "mmHg", UniversalStatus.FAVORABLE, "Typical resting MAP estimate (70–99 mmHg)", "PAM estimée habituelle (70–99 mmHg)"),
            ThresholdBand("map_abn", "map_estimate", "meaney_map_2000", ReferenceCategory.POPULATION_REFERENCE_INTERVAL, 100.0, None, "mmHg", UniversalStatus.ABNORMAL, "Elevated MAP estimate (>= 100 mmHg)", "PAM estimée élevée (>= 100 mmHg)"),
        ],
    ),
    ReferenceEntry(
        id="esc_score2_2021",
        indicator_id="score2",
        reference_type=ReferenceCategory.RISK_THRESHOLD,
        source_organization="European Society of Cardiology (ESC)",
        publication_title="SCORE2 risk prediction algorithms: new models to estimate 10-year risk of cardiovascular disease in Europe",
        authors="SCORE2 working group and ESC Cardiovascular risk collaboration",
        publication_year=2021,
        doi="10.1093/eurheartj/ehab309",
        pmid="34120177",
        url="https://doi.org/10.1093/eurheartj/ehab309",
        evidence_level="European Clinical Practice Guideline (ESC Prevention 2021)",
        applicability_notes="ESC 2021 Prevention thresholds are age-stratified (<50y: <2.5 / 2.5–7.4 / >=7.5%; 50–69y: <5 / 5–9.9 / >=10%).",
        thresholds=[
            ThresholdBand("sc2_lt50_low", "score2", "esc_score2_2021", ReferenceCategory.RISK_THRESHOLD, None, 2.5, "%", UniversalStatus.FAVORABLE, "Low-to-moderate 10y CVD risk (< 2.5%, age < 50)", "Risque CV à 10 ans faible à modéré (< 2,5 %, < 50 ans)", age_min=40, age_max=49),
            ThresholdBand("sc2_lt50_high", "score2", "esc_score2_2021", ReferenceCategory.RISK_THRESHOLD, 2.5, 7.5, "%", UniversalStatus.ABNORMAL, "High 10y CVD risk (2.5–7.4%, age < 50)", "Risque CV élevé (2,5–7,4 %, < 50 ans)", age_min=40, age_max=49),
            ThresholdBand("sc2_lt50_vhigh", "score2", "esc_score2_2021", ReferenceCategory.RISK_THRESHOLD, 7.5, None, "%", UniversalStatus.CONCERNING, "Very high 10y CVD risk (>= 7.5%, age < 50)", "Risque CV très élevé (>= 7,5 %, < 50 ans)", age_min=40, age_max=49),
            ThresholdBand("sc2_5069_low", "score2", "esc_score2_2021", ReferenceCategory.RISK_THRESHOLD, None, 5.0, "%", UniversalStatus.FAVORABLE, "Low-to-moderate 10y CVD risk (< 5.0%, age 50–69)", "Risque CV à 10 ans faible à modéré (< 5,0 %, 50–69 ans)", age_min=50, age_max=69),
            ThresholdBand("sc2_5069_high", "score2", "esc_score2_2021", ReferenceCategory.RISK_THRESHOLD, 5.0, 10.0, "%", UniversalStatus.ABNORMAL, "High 10y CVD risk (5.0–9.9%, age 50–69)", "Risque CV élevé (5,0–9,9 %, 50–69 ans)", age_min=50, age_max=69),
            ThresholdBand("sc2_5069_vhigh", "score2", "esc_score2_2021", ReferenceCategory.RISK_THRESHOLD, 10.0, None, "%", UniversalStatus.CONCERNING, "Very high 10y CVD risk (>= 10.0%, age 50–69)", "Risque CV très élevé (>= 10,0 %, 50–69 ans)", age_min=50, age_max=69),
        ],
    ),
    ReferenceEntry(
        id="esc_score2_op_2021",
        indicator_id="score2_op",
        reference_type=ReferenceCategory.RISK_THRESHOLD,
        source_organization="European Society of Cardiology (ESC)",
        publication_title="SCORE2-OP risk prediction algorithms: estimating incident cardiovascular event risk in older persons in four geographical risk regions",
        authors="SCORE2-OP working group and ESC Cardiovascular risk collaboration",
        publication_year=2021,
        doi="10.1093/eurheartj/ehab312",
        pmid="34120185",
        url="https://doi.org/10.1093/eurheartj/ehab312",
        evidence_level="European Clinical Practice Guideline (ESC Prevention 2021)",
        applicability_notes="Ages 70–89: < 7.5% low-to-moderate, 7.5–14.9% high, >= 15% very high 10-year CVD risk.",
        thresholds=[
            ThresholdBand("sc2op_low", "score2_op", "esc_score2_op_2021", ReferenceCategory.RISK_THRESHOLD, None, 7.5, "%", UniversalStatus.FAVORABLE, "Low-to-moderate risk (< 7.5%, >= 70y)", "Risque faible à modéré (< 7,5 %, >= 70 ans)", age_min=70, age_max=89),
            ThresholdBand("sc2op_high", "score2_op", "esc_score2_op_2021", ReferenceCategory.RISK_THRESHOLD, 7.5, 15.0, "%", UniversalStatus.ABNORMAL, "High risk (7.5–14.9%, >= 70y)", "Risque élevé (7,5–14,9 %, >= 70 ans)", age_min=70, age_max=89),
            ThresholdBand("sc2op_vhigh", "score2_op", "esc_score2_op_2021", ReferenceCategory.RISK_THRESHOLD, 15.0, None, "%", UniversalStatus.CONCERNING, "Very high risk (>= 15.0%, >= 70y)", "Risque très élevé (>= 15,0 %, >= 70 ans)", age_min=70, age_max=89),
        ],
    ),
    ReferenceEntry(
        id="kdigo_ckd_2024",
        indicator_id="egfr",
        reference_type=ReferenceCategory.DIAGNOSTIC_THRESHOLD,
        source_organization="KDIGO (Kidney Disease: Improving Global Outcomes)",
        publication_title="KDIGO 2024 Clinical Practice Guideline for the Evaluation and Management of Chronic Kidney Disease",
        authors="Kidney Disease: Improving Global Outcomes (KDIGO) CKD Work Group",
        publication_year=2024,
        doi="10.1016/j.kint.2023.10.018",
        pmid="38490803",
        url="https://doi.org/10.1016/j.kint.2023.10.018",
        evidence_level="International Clinical Practice Guideline",
        applicability_notes="CKD diagnosis requires persistence >= 3 months; isolated eGFR requires clinical confirmation.",
        thresholds=[
            ThresholdBand("egfr_fav", "egfr", "kdigo_ckd_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 60.0, None, "mL/min/1.73m²", UniversalStatus.FAVORABLE, "Preserved eGFR (>= 60)", "DFGe préservé (>= 60)"),
            ThresholdBand("egfr_g3a", "egfr", "kdigo_ckd_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 45.0, 60.0, "mL/min/1.73m²", UniversalStatus.ABNORMAL, "Mildly-moderately decreased eGFR (45–59)", "DFGe diminué (45–59)"),
            ThresholdBand("egfr_g3b", "egfr", "kdigo_ckd_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, 30.0, 45.0, "mL/min/1.73m²", UniversalStatus.CONCERNING, "Moderately-severely decreased eGFR (30–44)", "DFGe modérément à sévèrement diminué (30–44)"),
            ThresholdBand("egfr_g45", "egfr", "kdigo_ckd_2024", ReferenceCategory.DIAGNOSTIC_THRESHOLD, None, 30.0, "mL/min/1.73m²", UniversalStatus.URGENT, "Severely decreased eGFR (< 30)", "DFGe sévèrement diminué (< 30)"),
        ],
    ),
    ReferenceEntry(
        id="aha_cdc_hscrp_2003",
        indicator_id="hs_crp",
        reference_type=ReferenceCategory.RISK_THRESHOLD,
        source_organization="AHA / CDC",
        publication_title="Markers of inflammation and cardiovascular disease: application to clinical and public health practice",
        authors="Pearson TA, Mensah GA, Alexander RW, et al.",
        publication_year=2003,
        doi="10.1161/01.CIR.0000052939.59093.45",
        pmid="12551878",
        url="https://doi.org/10.1161/01.CIR.0000052939.59093.45",
        evidence_level="AHA/CDC Scientific Statement",
        applicability_notes="Applies strictly to high-sensitivity CRP (hs-CRP) in absence of acute infection/inflammation. Values > 10 mg/L typically reflect acute inflammation rather than baseline vascular risk.",
        thresholds=[
            ThresholdBand("hscrp_low", "hs_crp", "aha_cdc_hscrp_2003", ReferenceCategory.RISK_THRESHOLD, None, 1.0, "mg/L", UniversalStatus.FAVORABLE, "Low vascular inflammation (< 1.0 mg/L)", "Inflammation vasculaire basse (< 1,0 mg/L)"),
            ThresholdBand("hscrp_avg", "hs_crp", "aha_cdc_hscrp_2003", ReferenceCategory.RISK_THRESHOLD, 1.0, 3.0, "mg/L", UniversalStatus.WATCH, "Moderate hs-CRP (1.0–2.99 mg/L)", "hs-CRP modérée (1,0–2,99 mg/L)"),
            ThresholdBand("hscrp_high", "hs_crp", "aha_cdc_hscrp_2003", ReferenceCategory.RISK_THRESHOLD, 3.0, 10.0, "mg/L", UniversalStatus.ABNORMAL, "Elevated hs-CRP (3.0–9.99 mg/L)", "hs-CRP élevée (3,0–9,99 mg/L)"),
            ThresholdBand("hscrp_acute", "hs_crp", "aha_cdc_hscrp_2003", ReferenceCategory.RISK_THRESHOLD, 10.0, None, "mg/L", UniversalStatus.CONCERNING, "Possible acute inflammation (>= 10 mg/L; repeat when well)", "Inflammation aiguë possible (>= 10 mg/L)"),
        ],
    ),
    ReferenceEntry(
        id="forbes_1987",
        indicator_id="forbes_model",
        reference_type=ReferenceCategory.RESEARCH_OPTIMAL_RANGE,
        source_organization="Nutrition Reviews (Forbes GB)",
        publication_title="Lean body mass-body fat interrelationships in humans",
        authors="Forbes GB",
        publication_year=1987,
        doi="10.1111/j.1753-4887.1987.tb02684.x",
        pmid="3306482",
        url="https://doi.org/10.1111/j.1753-4887.1987.tb02684.x",
        evidence_level="Foundational Physiological Model",
        applicability_notes="Population-derived logarithmic relationship between FFM and FM (C ≈ 10.4 kg). Not an individualized guarantee; modified by resistance training, dietary protein, age, and rate of weight change.",
        thresholds=[],
    ),
]

REFERENCES_BY_ID: dict[str, ReferenceEntry] = {ref.id: ref for ref in SCIENTIFIC_REFERENCES}


def get_thresholds_for_indicator(
    indicator_id: str,
    sex: str = "not_provided",
    age_years: float | None = None,
) -> list[ThresholdBand]:
    """Retrieve matching indicator-specific threshold bands respecting sex and age stratification."""
    all_bands: list[ThresholdBand] = []
    for ref in SCIENTIFIC_REFERENCES:
        for band in ref.thresholds:
            if band.indicator_id != indicator_id:
                continue
            if band.sex != "all" and band.sex != sex:
                continue
            if band.age_min is not None and (age_years is None or age_years < band.age_min):
                continue
            if band.age_max is not None and (age_years is None or age_years > band.age_max):
                continue
            all_bands.append(band)
    return all_bands
