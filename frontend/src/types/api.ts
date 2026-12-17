export type UniversalStatus =
  | 'UNKNOWN'
  | 'FAVORABLE'
  | 'WATCH'
  | 'ABNORMAL'
  | 'CONCERNING'
  | 'URGENT';

export type ConfidenceLevel =
  | 'HIGH_CONFIDENCE'
  | 'MODERATE_CONFIDENCE'
  | 'LOW_CONFIDENCE'
  | 'INSUFFICIENT_DATA';

export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  gdpr_consent_at: string | null;
  created_at: string;
}

export interface UserSettings {
  language: 'en' | 'fr';
  unit_system: 'metric' | 'imperial';
  date_format: string;
  reference_population: string;
  preferred_lipid_unit: 'mmol/L' | 'mg/dL';
  preferred_glucose_unit: 'mmol/L' | 'mg/dL';
  notifications_enabled: boolean;
  device_profiles?: Record<string, unknown> | null;
}

export interface UserProfile {
  date_of_birth: string | null;
  biological_sex: string;
  gender_identity: string | null;
  height_cm: number | null;
  ethnicity_reference: string;
  country_code: string | null;
  european_risk_region: string;
  smoking_status: string;
  family_cvd_history: string;
  family_metabolic_history: string;
  hypertension_status: string;
  diabetes_status: string;
  sleep_apnea_status: string;
  prior_cvd_status: string;
  allergies: string | null;
  medical_history_summary: string | null;
  notes: string | null;
  updated_at?: string | null;
}

export interface MeasurementRecord {
  id: string;
  measurement_type: string;
  custom_label: string | null;
  value: number;
  unit: string;
  measured_at: string;
  source_category: string;
  measurement_method: string | null;
  device_or_lab: string | null;
  conditions: string | null;
  origin_kind: string;
  quality_flag: string | null;
  notes: string | null;
  created_at: string;
}

export interface BodyCompositionRecord {
  id: string;
  measured_at: string;
  method_type: string;
  origin_kind: string;
  source_category: string;
  device_or_lab: string | null;
  conditions: string | null;
  notes: string | null;
  total_body_mass_kg: number | null;
  body_fat_percentage: number | null;
  fat_mass_kg: number | null;
  fat_free_mass_kg: number | null;
  lean_mass_kg: number | null;
  skeletal_muscle_mass_kg: number | null;
  appendicular_lean_mass_kg: number | null;
  visceral_adipose_estimate: number | null;
  visceral_adipose_unit: string | null;
  subcutaneous_fat_estimate: number | null;
  total_body_water_pct: number | null;
  bone_mass_kg: number | null;
  phase_angle_deg: number | null;
  segmental_muscle?: Record<string, number> | null;
  segmental_fat?: Record<string, number> | null;
  created_at: string;
}

export interface LabResultRecord {
  id: string;
  category: string;
  marker_code: string;
  marker_name: string | null;
  value: number;
  unit: string;
  ref_lower: number | null;
  ref_upper: number | null;
  ref_text: string | null;
  laboratory_name: string | null;
  collected_at: string;
  fasting_status: string;
  methodology: string | null;
  sample_quality: string | null;
  source_category: string;
  notes: string | null;
  created_at: string;
}

export interface ReferenceBand {
  lower_bound: number | null;
  upper_bound: number | null;
  upper_inclusive: boolean;
  status: UniversalStatus;
  label_en: string;
  label_fr: string;
  unit: string;
  reference_category: string;
}

export interface IndicatorSnapshotItem {
  indicator_id: string;
  name: string;
  name_fr: string;
  category: string;
  value: number | null;
  unit: string;
  calculable: boolean;
  status: UniversalStatus;
  status_label_en: string;
  status_label_fr: string;
  has_validated_threshold: boolean;
  reference_category: string | null;
  reference_bands?: ReferenceBand[];
  confidence: ConfidenceLevel;
  formula: string;
  inputs_used: Record<string, unknown>;
  missing_inputs: string[];
  warnings: string[];
  explanation_en: string;
  explanation_fr: string;
  scientific_reference: string;
  reference_id: string | null;
  limitations: string;
  limitations_fr: string;
  observation_date: string | null;
}

export interface AlertRecord {
  id: string;
  rule_id: string;
  alert_key: string;
  alert_type: 'individual' | 'combined' | 'urgent';
  state: string;
  severity: string;
  is_active: boolean;
  title_en: string;
  title_fr: string;
  message_en: string;
  message_fr: string;
  explanation_en: string;
  explanation_fr: string;
  triggered_variables: Record<string, unknown>;
  thresholds_used: Record<string, unknown>;
  scientific_reference: string;
  classification_type: string;
  first_detected_at: string;
  last_confirmed_at: string;
  confirmation_count: number;
  acknowledged_at: string | null;
  acknowledged_note: string | null;
  resolved_at: string | null;
  resolution_reason: string | null;
}

export interface AlertTransitionRecord {
  id: string;
  from_state: string;
  to_state: string;
  transitioned_at: string;
  reason: string;
  trigger_data: Record<string, unknown>;
  data_quality_note: string | null;
}

export interface AssessmentRecord {
  id: string;
  assessed_at: string;
  overall_status: UniversalStatus;
  overall_confidence: ConfidenceLevel;
  indicator_snapshot: Record<string, IndicatorSnapshotItem>;
  individual_findings: Array<Record<string, unknown>>;
  combined_findings: Array<Record<string, unknown>>;
  data_quality_report: {
    overall_confidence: ConfidenceLevel;
    completeness_score: number;
    issue_count: number;
    error_count: number;
    warning_count: number;
    issues: Array<{
      code: string;
      severity: string;
      category: string;
      variable: string;
      message_en: string;
      message_fr: string;
    }>;
    uncertainty_dimensions: Record<string, string>;
  };
  missing_priority_data: Array<{
    variable: string;
    priority: string;
    reason_en: string;
    reason_fr: string;
  }>;
}

export interface OptimizationRecord {
  id: string;
  computed_at: string;
  status: 'feasible' | 'insufficient_data' | 'constrained';
  confidence_level: ConfidenceLevel;
  summary_message_en: string;
  summary_message_fr: string;
  current_state_vector: Record<string, unknown>;
  weight_range: {
    current_weight_kg: number;
    target_min_kg: number;
    target_max_kg: number;
    uncertainty_margin_kg: number;
    derived_from: string;
  } | null;
  body_composition_targets: Record<string, unknown> | null;
  pareto_frontier: Array<{
    target_weight_kg: number;
    target_fat_mass_kg: number;
    target_ffm_kg: number;
    target_body_fat_pct: number;
    target_fmi: number;
    target_ffmi: number;
    delta_weight_kg: number;
    delta_fat_mass_kg: number;
    delta_ffm_kg: number;
    obj_adiposity_distance: number;
    obj_lean_loss_kg: number;
    tradeoff_note_en: string;
    tradeoff_note_fr: string;
  }>;
  forbes_projection: Record<string, unknown> | null;
  uncertainty_analysis: Record<string, unknown>;
  missing_inputs: string[];
  limitations: string[];
}

export interface ScientificReferenceRecord {
  id: string;
  indicator_id: string;
  reference_type: string;
  source_organization: string;
  publication_title: string;
  authors: string;
  publication_year: number;
  doi: string | null;
  pmid: string | null;
  url: string | null;
  evidence_level: string;
  verification_status: string;
  last_verification_date: string;
  applicability_notes: string;
  thresholds: Array<{
    id: string;
    indicator_id: string;
    reference_category: string;
    lower_bound: number | null;
    upper_bound: number | null;
    unit: string;
    assigned_status: UniversalStatus;
    label_en: string;
    label_fr: string;
    sex: string;
  }>;
}
