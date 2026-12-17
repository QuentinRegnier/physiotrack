import React, { useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardList,
  RefreshCw,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import { apiRequest } from '../services/api';
import type {
  AlertRecord,
  AssessmentRecord,
  BodyCompositionRecord,
  IndicatorSnapshotItem,
  LabResultRecord,
  MeasurementRecord,
  UserProfile,
} from '../types/api';
import { MetricCard } from '../components/MetricCard';
import { IndicatorDetailModal } from '../components/IndicatorDetailModal';
import { OnboardingWizard } from '../components/OnboardingWizard';
import { ConfidenceBadge, StatusBadge } from '../components/StatusBadge';
import { PdfExportButton } from '../components/PdfExportButton';
import { VariableEvolutionPanel, type EvolutionPoint } from '../components/charts/VariableEvolutionPanel';
import {
  RHR_BANDS,
  SYSTOLIC_BP_BANDS,
  buildRawIndicatorSnapshot,
  evaluateBandStatus,
  getBodyFatPctBands,
  getFastingGlucoseBands,
  getHbA1cBands,
  getLdlBands,
  getWaistBands,
} from '../data/overviewMetricEducation';
import { formatClinicalLabel, formatDate, formatNumber } from '../i18n';
import type { NavSection } from '../layouts/AppLayout';

interface LatestPair<T> {
  latest: T;
  previous: T | null;
}

interface ModalState {
  indicator: IndicatorSnapshotItem;
  evolutionPoints?: EvolutionPoint[];
  evolutionColor?: string;
  actionLink?: { label: string; onClick: () => void } | null;
}

interface Props {
  onNavigate: (section: NavSection) => void;
}

export const OverviewPage: React.FC<Props> = ({ onNavigate }) => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();
  const [modalState, setModalState] = useState<ModalState | null>(null);
  const [wizardOpen, setWizardOpen] = useState(false);
  const [selectedQuickChart, setSelectedQuickChart] = useState<string>('weight');

  const profileQ = useQuery({
    queryKey: ['profile'],
    queryFn: () => apiRequest<UserProfile>('/profile'),
  });
  const assessmentQ = useQuery({
    queryKey: ['assessment-latest'],
    queryFn: () => apiRequest<AssessmentRecord>('/assessment/latest'),
  });
  const latestMeasQ = useQuery({
    queryKey: ['measurements-latest'],
    queryFn: () => apiRequest<Record<string, LatestPair<MeasurementRecord>>>('/measurements/latest'),
  });
  const allMeasQ = useQuery({
    queryKey: ['measurements-all'],
    queryFn: () => apiRequest<MeasurementRecord[]>('/measurements?limit=500'),
  });
  const latestBcQ = useQuery({
    queryKey: ['bodycomp-latest'],
    queryFn: () => apiRequest<BodyCompositionRecord | null>('/body-composition/latest'),
  });
  const allBcQ = useQuery({
    queryKey: ['bodycomp-all'],
    queryFn: () => apiRequest<BodyCompositionRecord[]>('/body-composition?limit=200'),
  });
  const latestLabsQ = useQuery({
    queryKey: ['labs-latest'],
    queryFn: () => apiRequest<Record<string, LatestPair<LabResultRecord>>>('/labs/latest'),
  });
  const allLabsQ = useQuery({
    queryKey: ['labs-all'],
    queryFn: () => apiRequest<LabResultRecord[]>('/labs?limit=500'),
  });
  const activeAlertsQ = useQuery({
    queryKey: ['alerts-active'],
    queryFn: () => apiRequest<AlertRecord[]>('/alerts/active'),
  });

  const runAssessmentMut = useMutation({
    mutationFn: () => apiRequest<AssessmentRecord>('/assessment/run', { method: 'POST' }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assessment-latest'] });
      qc.invalidateQueries({ queryKey: ['alerts-active'] });
    },
  });

  const sex = profileQ.data?.biological_sex || 'not_provided';
  const heightCm = profileQ.data?.height_cm ?? null;
  const snap = assessmentQ.data?.indicator_snapshot || {};
  const meas = latestMeasQ.data || {};
  const bc = latestBcQ.data || null;
  const labs = latestLabsQ.data || {};
  const alerts = activeAlertsQ.data || [];
  const dq = assessmentQ.data?.data_quality_report;
  const missing = assessmentQ.data?.missing_priority_data || [];

  const getInd = (id: string): IndicatorSnapshotItem | null => snap[id] || null;

  // Build longitudinal evolution series for every key Overview metric
  const evolutionSeries = useMemo(() => {
    const measRows = allMeasQ.data || [];
    const bcRows = allBcQ.data || [];
    const labRows = allLabsQ.data || [];

    const measPoints = (mtype: string, refLower?: number | null, refUpper?: number | null): EvolutionPoint[] =>
      measRows
        .filter((r) => r.measurement_type === mtype)
        .map((r) => ({
          date: r.measured_at,
          value: r.value,
          unit: r.unit,
          refLower: refLower ?? null,
          refUpper: refUpper ?? null,
          context: r.conditions || r.device_or_lab || null,
        }));

    const bcPoints = (
      getter: (r: BodyCompositionRecord) => number | null | undefined,
      unit: string,
      refLower?: number | null,
      refUpper?: number | null
    ): EvolutionPoint[] =>
      bcRows
        .map((r) => {
          const val = getter(r);
          if (val === null || val === undefined) return null;
          return {
            date: r.measured_at,
            value: val,
            unit,
            refLower: refLower ?? null,
            refUpper: refUpper ?? null,
            context: r.device_or_lab || r.method_type,
          } as EvolutionPoint;
        })
        .filter((x): x is EvolutionPoint => x !== null);

    const labPoints = (code: string, fallbackLo?: number, fallbackHi?: number): EvolutionPoint[] =>
      labRows
        .filter((r) => r.marker_code === code)
        .map((r) => ({
          date: r.collected_at,
          value: r.value,
          unit: r.unit,
          refLower: r.ref_lower ?? fallbackLo ?? null,
          refUpper: r.ref_upper ?? fallbackHi ?? null,
          context: r.laboratory_name || (r.fasting_status === 'fasting' ? (isFr ? 'À jeun' : 'Fasting') : null),
        }));

    const weightPts = measPoints('weight');
    const waistPts = measPoints('waist_circumference', null, sex === 'female' ? 80 : 94);
    const heightM = heightCm && heightCm > 0 ? heightCm / 100 : null;

    const bmiPts: EvolutionPoint[] = heightM
      ? weightPts.map((pt) => ({
          date: pt.date,
          value: Math.round((pt.value / (heightM * heightM)) * 100) / 100,
          unit: 'kg/m²',
          refLower: 18.5,
          refUpper: 24.9,
        }))
      : [];

    const whtrPts: EvolutionPoint[] = heightCm
      ? waistPts.map((pt) => ({
          date: pt.date,
          value: Math.round((pt.value / heightCm) * 1000) / 1000,
          unit: 'ratio',
          refLower: 0.4,
          refUpper: 0.5,
        }))
      : [];

    return {
      weight: weightPts,
      bmi: bmiPts,
      waist_circumference: waistPts,
      whtr: whtrPts,
      body_fat_percentage: bcPoints((r) => r.body_fat_percentage, '%', sex === 'female' ? 14 : 6, sex === 'female' ? 32 : 22),
      fat_mass_kg: bcPoints((r) => r.fat_mass_kg, 'kg'),
      fat_free_mass_kg: bcPoints((r) => r.fat_free_mass_kg ?? r.lean_mass_kg, 'kg'),
      skeletal_muscle_mass_kg: bcPoints((r) => r.skeletal_muscle_mass_kg, 'kg'),
      systolic_bp: measPoints('systolic_bp', 90, 120),
      diastolic_bp: measPoints('diastolic_bp', 60, 80),
      resting_heart_rate: measPoints('resting_heart_rate', 50, 80),
      hba1c: labPoints('hba1c', 4.0, 5.6),
      fasting_glucose: labPoints('fasting_glucose'),
      ldl_cholesterol: labPoints('ldl_cholesterol'),
      hdl_cholesterol: labPoints('hdl_cholesterol'),
      triglycerides: labPoints('triglycerides'),
    };
  }, [allMeasQ.data, allBcQ.data, allLabsQ.data, heightCm, sex, isFr]);

  // Quick-access chart options on Overview Hub
  const quickChartOptions = useMemo(() => {
    const defs: Array<{ key: keyof typeof evolutionSeries; label: string; unit: string; color: string }> = [
      { key: 'weight', label: t('measurements.types.weight'), unit: meas.weight?.latest?.unit ?? 'kg', color: '#0B1F3A' },
      { key: 'bmi', label: isFr ? 'IMC' : 'BMI', unit: 'kg/m²', color: '#0D9488' },
      { key: 'waist_circumference', label: t('measurements.types.waist_circumference'), unit: meas.waist_circumference?.latest?.unit ?? 'cm', color: '#0284C7' },
      { key: 'whtr', label: 'WHtR', unit: 'ratio', color: '#7C3AED' },
      { key: 'body_fat_percentage', label: t('bodyComp.bodyFatPct'), unit: '%', color: '#D97706' },
      { key: 'fat_free_mass_kg', label: t('bodyComp.fatFreeMass'), unit: 'kg', color: '#059669' },
      { key: 'skeletal_muscle_mass_kg', label: t('bodyComp.smm'), unit: 'kg', color: '#10B981' },
      { key: 'systolic_bp', label: t('cardio.sbp'), unit: 'mmHg', color: '#DC2626' },
      { key: 'diastolic_bp', label: t('cardio.dbp'), unit: 'mmHg', color: '#2563EB' },
      { key: 'resting_heart_rate', label: t('measurements.types.resting_heart_rate'), unit: 'bpm', color: '#0D9488' },
      { key: 'fasting_glucose', label: isFr ? 'Glycémie à jeun' : 'Fasting Glucose', unit: labs.fasting_glucose?.latest?.unit ?? 'mmol/L', color: '#E11D48' },
      { key: 'hba1c', label: 'HbA1c', unit: labs.hba1c?.latest?.unit ?? '%', color: '#9333EA' },
      { key: 'ldl_cholesterol', label: isFr ? 'Cholestérol LDL' : 'LDL Cholesterol', unit: labs.ldl_cholesterol?.latest?.unit ?? 'mmol/L', color: '#EA580C' },
      { key: 'hdl_cholesterol', label: isFr ? 'Cholestérol HDL' : 'HDL Cholesterol', unit: labs.hdl_cholesterol?.latest?.unit ?? 'mmol/L', color: '#16A34A' },
      { key: 'triglycerides', label: isFr ? 'Triglycérides' : 'Triglycerides', unit: labs.triglycerides?.latest?.unit ?? 'mmol/L', color: '#CA8A04' },
    ];
    return defs;
  }, [t, isFr, meas, labs]);

  const activeQuickChart = useMemo(() => {
    const requested = quickChartOptions.find((o) => o.key === selectedQuickChart);
    if (requested && evolutionSeries[requested.key].length > 0) return requested;
    const firstWithData = quickChartOptions.find((o) => evolutionSeries[o.key].length > 0);
    return firstWithData || quickChartOptions[0];
  }, [quickChartOptions, selectedQuickChart, evolutionSeries]);

  // Accurately evaluated raw parameters (no more mismatched indicators like HOMA-IR on Fasting Glucose!)
  const waistBands = getWaistBands(sex);
  const waistEval = evaluateBandStatus(meas.waist_circumference?.latest?.value ?? null, waistBands);

  const bfVal = bc?.body_fat_percentage ?? getInd('rfm')?.value ?? null;
  const bfBands = getBodyFatPctBands(sex);
  const bfEval = evaluateBandStatus(bfVal, bfBands);

  const glucoseUnit = labs.fasting_glucose?.latest?.unit ?? 'mmol/L';
  const glucoseVal = labs.fasting_glucose?.latest?.value ?? null;
  const glucoseBands = getFastingGlucoseBands(glucoseUnit);
  const glucoseEval = evaluateBandStatus(glucoseVal, glucoseBands);

  const hba1cUnit = labs.hba1c?.latest?.unit ?? '%';
  const hba1cVal = labs.hba1c?.latest?.value ?? null;
  const hba1cBands = getHbA1cBands(hba1cUnit);
  const hba1cEval = evaluateBandStatus(hba1cVal, hba1cBands);

  const sbpVal = meas.systolic_bp?.latest?.value ?? null;
  const dbpVal = meas.diastolic_bp?.latest?.value ?? null;
  const bpDisplay = sbpVal !== null && dbpVal !== null ? `${Math.round(sbpVal)}/${Math.round(dbpVal)}` : null;
  const bpEval = evaluateBandStatus(sbpVal, SYSTOLIC_BP_BANDS);

  const rhrVal = meas.resting_heart_rate?.latest?.value ?? null;
  const rhrEval = evaluateBandStatus(rhrVal, RHR_BANDS);

  const ldlVal = labs.ldl_cholesterol?.latest?.value ?? null;
  const ldlUnit = labs.ldl_cholesterol?.latest?.unit ?? 'mmol/L';
  const ldlBands = getLdlBands(ldlUnit);
  const ldlEval = evaluateBandStatus(ldlVal, ldlBands);

  const lipidSummary =
    labs.ldl_cholesterol?.latest || labs.hdl_cholesterol?.latest || labs.triglycerides?.latest
      ? [
          labs.ldl_cholesterol?.latest ? `LDL ${formatNumber(labs.ldl_cholesterol.latest.value, 2)}` : null,
          labs.hdl_cholesterol?.latest ? `HDL ${formatNumber(labs.hdl_cholesterol.latest.value, 2)}` : null,
          labs.triglycerides?.latest ? `TG ${formatNumber(labs.triglycerides.latest.value, 2)}` : null,
        ]
          .filter(Boolean)
          .join(' · ')
      : null;

  const score2Ind = getInd('score2')?.calculable
    ? getInd('score2')
    : getInd('score2_op')?.calculable
      ? getInd('score2_op')
      : getInd('score2');

  const openCalculatedIndicator = (
    id: string,
    fallbackSection: NavSection,
    points?: EvolutionPoint[],
    color?: string,
    sectionLabel?: string
  ) => {
    const ind = getInd(id);
    if (ind) {
      setModalState({
        indicator: ind,
        evolutionPoints: points,
        evolutionColor: color,
        actionLink: sectionLabel
          ? { label: sectionLabel, onClick: () => onNavigate(fallbackSection) }
          : null,
      });
    } else {
      onNavigate(fallbackSection);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Row */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-navy-900">{t('overview.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('overview.subtitle')}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <PdfExportButton
            section="full"
            label={isFr ? 'Exporter PDF complet' : 'Export Full PDF'}
          />
          <button
            type="button"
            onClick={() => setWizardOpen(true)}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Sparkles className="h-4 w-4 text-teal-600" />
            {t('overview.startOnboarding')}
          </button>
          <button
            type="button"
            disabled={runAssessmentMut.isPending}
            onClick={() => runAssessmentMut.mutate()}
            className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${runAssessmentMut.isPending ? 'animate-spin' : ''}`} />
            {t('overview.runAssessment')}
          </button>
        </div>
      </div>

      {/* Top Status Strip */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs flex items-center justify-between">
          <div>
            <div className="text-xs font-medium text-slate-500">{t('overview.activeAlerts')}</div>
            <div className="mt-1 text-2xl font-bold text-slate-900">{alerts.length}</div>
          </div>
          <button
            type="button"
            onClick={() => onNavigate('alerts')}
            className="rounded-lg bg-slate-100 px-3 py-1.5 text-xs font-semibold text-navy-900 hover:bg-slate-200"
          >
            {t('overview.viewAll')}
          </button>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs flex items-center justify-between">
          <div>
            <div className="text-xs font-medium text-slate-500">{t('overview.completeness')}</div>
            <div className="mt-1 text-2xl font-bold text-slate-900">
              {dq ? `${Math.round(dq.completeness_score * 100)}%` : '—'}
            </div>
          </div>
          {assessmentQ.data && <ConfidenceBadge level={assessmentQ.data.overall_confidence} />}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs flex items-center justify-between">
          <div>
            <div className="text-xs font-medium text-slate-500">{t('assessment.title')}</div>
            <div className="mt-1 text-xs text-slate-500">
              {assessmentQ.data ? formatDate(assessmentQ.data.assessed_at, true) : '—'}
            </div>
          </div>
          {assessmentQ.data && <StatusBadge status={assessmentQ.data.overall_status} size="md" />}
        </div>
      </div>

      {/* Primary KPI Grid — Every card opens its OWN detail modal with gauge + evolution chart + recommendations */}
      <section>
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
            {t('overview.latestMeasurements')}
          </h2>
          <span className="text-xs text-slate-400">
            {isFr
              ? 'Cliquez sur une carte pour voir sa jauge, sa courbe d’évolution et ses recommandations'
              : 'Click any card to inspect its gauge, evolution chart, and recommendations'}
          </span>
        </div>

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {/* Weight */}
          <MetricCard
            title={t('measurements.types.weight')}
            value={meas.weight?.latest?.value ?? null}
            unit={meas.weight?.latest?.unit ?? 'kg'}
            date={meas.weight?.latest?.measured_at}
            previousValue={meas.weight?.previous?.value}
            status={meas.weight?.latest ? 'FAVORABLE' : 'UNKNOWN'}
            qualityNote={meas.weight?.latest?.source_category}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'weight',
                  nameEn: 'Body Weight',
                  nameFr: 'Poids corporel',
                  category: 'anthropometry',
                  value: meas.weight?.latest?.value ?? null,
                  unit: meas.weight?.latest?.unit ?? 'kg',
                  date: meas.weight?.latest?.measured_at ?? null,
                  bands: [],
                  referenceCitation: 'WHO Anthropometry & Longitudinal Body Mass Monitoring',
                  limitationsEn: 'Total weight alone cannot separate fat mass, skeletal muscle, and daily water fluctuations.',
                  limitationsFr: 'Le poids total seul ne distingue pas la masse grasse, le muscle ni les variations hydriques quotidiennes.',
                }),
                evolutionPoints: evolutionSeries.weight,
                evolutionColor: '#0B1F3A',
                actionLink: {
                  label: isFr ? 'Ouvrir Mesures' : 'Open Measurements',
                  onClick: () => onNavigate('measurements'),
                },
              })
            }
          />

          {/* BMI */}
          <MetricCard
            title={isFr ? getInd('bmi')?.name_fr || 'IMC' : getInd('bmi')?.name || 'BMI'}
            value={getInd('bmi')?.value ?? null}
            unit={getInd('bmi')?.unit ?? 'kg/m²'}
            date={getInd('bmi')?.observation_date}
            status={getInd('bmi')?.status ?? 'UNKNOWN'}
            referenceRange={isFr ? getInd('bmi')?.status_label_fr : getInd('bmi')?.status_label_en}
            confidence={getInd('bmi')?.confidence}
            onClick={() =>
              openCalculatedIndicator(
                'bmi',
                'indicators',
                evolutionSeries.bmi,
                '#0D9488',
                isFr ? 'Voir tous les indicateurs' : 'Open Scientific Indicators'
              )
            }
          />

          {/* Waist Circumference */}
          <MetricCard
            title={t('measurements.types.waist_circumference')}
            value={meas.waist_circumference?.latest?.value ?? null}
            unit={meas.waist_circumference?.latest?.unit ?? 'cm'}
            date={meas.waist_circumference?.latest?.measured_at}
            previousValue={meas.waist_circumference?.previous?.value}
            status={meas.waist_circumference?.latest ? waistEval.status : 'UNKNOWN'}
            referenceRange={meas.waist_circumference?.latest ? (isFr ? waistEval.labelFr : waistEval.labelEn) : undefined}
            qualityNote={meas.waist_circumference?.latest?.source_category}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'waist_circumference',
                  nameEn: 'Waist Circumference',
                  nameFr: 'Tour de taille',
                  category: 'anthropometry',
                  value: meas.waist_circumference?.latest?.value ?? null,
                  unit: meas.waist_circumference?.latest?.unit ?? 'cm',
                  date: meas.waist_circumference?.latest?.measured_at ?? null,
                  bands: waistBands,
                  referenceCitation: 'WHO (2008): Waist Circumference and Waist-Hip Ratio Expert Consultation',
                  limitationsEn: 'Standardized tape placement (midpoint between lowest rib and iliac crest, end of normal exhale) is essential for reproducibility.',
                  limitationsFr: 'Le positionnement constant du mètre ruban (mi-distance entre dernière côte et crête iliaque, fin d’expiration douce) est indispensable.',
                }),
                evolutionPoints: evolutionSeries.waist_circumference,
                evolutionColor: '#0284C7',
                actionLink: {
                  label: isFr ? 'Ouvrir Mesures' : 'Open Measurements',
                  onClick: () => onNavigate('measurements'),
                },
              })
            }
          />

          {/* WHtR */}
          <MetricCard
            title={isFr ? getInd('whtr')?.name_fr || 'RTH (WHtR)' : getInd('whtr')?.name || 'Waist-to-Height Ratio'}
            value={getInd('whtr')?.value ?? null}
            unit={getInd('whtr')?.unit ?? 'ratio'}
            date={getInd('whtr')?.observation_date}
            status={getInd('whtr')?.status ?? 'UNKNOWN'}
            referenceRange={isFr ? getInd('whtr')?.status_label_fr : getInd('whtr')?.status_label_en}
            confidence={getInd('whtr')?.confidence}
            onClick={() =>
              openCalculatedIndicator(
                'whtr',
                'indicators',
                evolutionSeries.whtr,
                '#7C3AED',
                isFr ? 'Voir tous les indicateurs' : 'Open Scientific Indicators'
              )
            }
          />

          {/* Body Fat % */}
          <MetricCard
            title={t('bodyComp.bodyFatPct')}
            value={bfVal}
            unit="%"
            date={bc?.measured_at ?? getInd('rfm')?.observation_date}
            status={bfVal !== null ? bfEval.status : 'UNKNOWN'}
            referenceRange={
              bfVal !== null
                ? isFr
                  ? bfEval.labelFr
                  : bfEval.labelEn
                : undefined
            }
            confidence={bc?.method_type === 'dxa' ? 'HIGH_CONFIDENCE' : bc ? 'MODERATE_CONFIDENCE' : getInd('rfm')?.confidence}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'body_fat_percentage',
                  nameEn: 'Body Fat Percentage',
                  nameFr: 'Masse grasse (%)',
                  category: 'body_composition',
                  value: bfVal,
                  unit: '%',
                  date: bc?.measured_at ?? getInd('rfm')?.observation_date ?? null,
                  bands: bfBands,
                  referenceCitation: 'Gallagher et al. (AJCN 2000) / ACE Body Fat Categories',
                  limitationsEn: 'Consumer BIA scales fluctuate ±2–4% with hydration; DXA is the clinical reference method.',
                  limitationsFr: 'Les balances impédancemètres varient de ±2 à 4 % selon l’hydratation ; la DXA reste la référence clinique.',
                  confidence: bc?.method_type === 'dxa' ? 'HIGH_CONFIDENCE' : 'MODERATE_CONFIDENCE',
                }),
                evolutionPoints: evolutionSeries.body_fat_percentage,
                evolutionColor: '#D97706',
                actionLink: {
                  label: isFr ? 'Ouvrir Composition corporelle' : 'Open Body Composition',
                  onClick: () => onNavigate('bodyComposition'),
                },
              })
            }
          />

          {/* Fat Mass (kg) */}
          <MetricCard
            title={t('bodyComp.fatMass')}
            value={bc?.fat_mass_kg ?? null}
            unit="kg"
            date={bc?.measured_at}
            status={getInd('fmi')?.status ?? (bc?.fat_mass_kg !== null && bc?.fat_mass_kg !== undefined ? 'FAVORABLE' : 'UNKNOWN')}
            referenceRange={getInd('fmi')?.value ? `FMI: ${formatNumber(getInd('fmi')?.value, 1)} kg/m²` : undefined}
            confidence={getInd('fmi')?.confidence}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'fat_mass_kg',
                  nameEn: 'Fat Mass (kg)',
                  nameFr: 'Masse grasse (kg)',
                  category: 'body_composition',
                  value: bc?.fat_mass_kg ?? null,
                  unit: 'kg',
                  date: bc?.measured_at ?? null,
                  bands: [],
                  referenceCitation: 'Kelly et al. (PLoS ONE 2009) — DXA Body Composition Reference Ranges (FMI)',
                  limitationsEn: 'Interpret absolute fat mass relative to height using FMI (Fat Mass Index, kg/m²).',
                  limitationsFr: 'La masse grasse absolue (kg) s’interprète en lien avec la taille via l’indice FMI (kg/m²).',
                  inputsUsed: getInd('fmi')?.value ? { fmi: `${getInd('fmi')?.value} kg/m²` } : {},
                }),
                evolutionPoints: evolutionSeries.fat_mass_kg,
                evolutionColor: '#EA580C',
                actionLink: {
                  label: isFr ? 'Ouvrir Composition corporelle' : 'Open Body Composition',
                  onClick: () => onNavigate('bodyComposition'),
                },
              })
            }
          />

          {/* Fat-Free Mass (kg) */}
          <MetricCard
            title={t('bodyComp.fatFreeMass')}
            value={bc?.fat_free_mass_kg ?? bc?.lean_mass_kg ?? null}
            unit="kg"
            date={bc?.measured_at}
            status={getInd('ffmi')?.status ?? (bc?.fat_free_mass_kg || bc?.lean_mass_kg ? 'FAVORABLE' : 'UNKNOWN')}
            referenceRange={getInd('ffmi')?.value ? `FFMI: ${formatNumber(getInd('ffmi')?.value, 1)} kg/m²` : undefined}
            confidence={getInd('ffmi')?.confidence}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'fat_free_mass_kg',
                  nameEn: 'Fat-Free Mass (kg)',
                  nameFr: 'Masse non grasse / maigre (kg)',
                  category: 'body_composition',
                  value: bc?.fat_free_mass_kg ?? bc?.lean_mass_kg ?? null,
                  unit: 'kg',
                  date: bc?.measured_at ?? null,
                  bands: [],
                  referenceCitation: 'Schutz et al. (Int J Obes 2002) — Fat-Free Mass Index Reference Standards',
                  limitationsEn: 'Includes water, bone, and organs alongside skeletal muscle; hydration shifts BIA readings.',
                  limitationsFr: 'Inclut l’eau, les os et les organes en plus du muscle ; l’hydratation influence la mesure BIA.',
                  inputsUsed: getInd('ffmi')?.value ? { ffmi: `${getInd('ffmi')?.value} kg/m²` } : {},
                }),
                evolutionPoints: evolutionSeries.fat_free_mass_kg,
                evolutionColor: '#059669',
                actionLink: {
                  label: isFr ? 'Ouvrir Composition corporelle' : 'Open Body Composition',
                  onClick: () => onNavigate('bodyComposition'),
                },
              })
            }
          />

          {/* Skeletal Muscle Mass (kg) */}
          <MetricCard
            title={t('bodyComp.smm')}
            value={bc?.skeletal_muscle_mass_kg ?? null}
            unit="kg"
            date={bc?.measured_at}
            status={getInd('smi_height')?.status ?? (bc?.skeletal_muscle_mass_kg ? 'FAVORABLE' : 'UNKNOWN')}
            referenceRange={getInd('smi_height')?.value ? `SMI: ${formatNumber(getInd('smi_height')?.value, 1)} kg/m²` : undefined}
            confidence={getInd('smi_height')?.confidence}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'skeletal_muscle_mass_kg',
                  nameEn: 'Skeletal Muscle Mass (kg)',
                  nameFr: 'Masse musculaire squelettique (kg)',
                  category: 'body_composition',
                  value: bc?.skeletal_muscle_mass_kg ?? null,
                  unit: 'kg',
                  date: bc?.measured_at ?? null,
                  bands: [],
                  referenceCitation: 'Janssen et al. (JAGS 2002) & EWGSOP2 (2019)',
                  limitationsEn: 'BIA devices estimate SMM from proprietary equations; follow trends on the same device.',
                  limitationsFr: 'Les balances BIA estiment la masse musculaire par équation ; privilégier le suivi longitudinal sur le même appareil.',
                  inputsUsed: getInd('smi_height')?.value ? { smi_height: `${getInd('smi_height')?.value} kg/m²` } : {},
                }),
                evolutionPoints: evolutionSeries.skeletal_muscle_mass_kg,
                evolutionColor: '#10B981',
                actionLink: {
                  label: isFr ? 'Ouvrir Composition corporelle' : 'Open Body Composition',
                  onClick: () => onNavigate('bodyComposition'),
                },
              })
            }
          />

          {/* Blood Pressure */}
          <MetricCard
            title={`${t('cardio.sbp')} / ${t('cardio.dbp')}`}
            value={bpDisplay}
            unit="mmHg"
            date={meas.systolic_bp?.latest?.measured_at}
            status={sbpVal !== null ? bpEval.status : 'UNKNOWN'}
            referenceRange={sbpVal !== null ? (isFr ? bpEval.labelFr : bpEval.labelEn) : undefined}
            confidence={getInd('pulse_pressure')?.confidence}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'systolic_bp',
                  nameEn: 'Blood Pressure (Systolic / Diastolic)',
                  nameFr: 'Tension artérielle (Systolique / Diastolique)',
                  category: 'cardiovascular',
                  value: sbpVal,
                  unit: 'mmHg',
                  date: meas.systolic_bp?.latest?.measured_at ?? null,
                  bands: SYSTOLIC_BP_BANDS,
                  referenceCitation: 'ESC/ESH (2018 & 2024) Guidelines for the Management of Arterial Hypertension',
                  limitationsEn: 'Single measurements can be raised by stress, caffeine, or activity; average home readings after 5 min seated rest.',
                  limitationsFr: 'Une prise isolée peut être majorée par le stress, la caféine ou l’effort ; privilégier la moyenne d’automesures au repos (5 min assis).',
                  inputsUsed: {
                    ...(sbpVal !== null ? { systolic_bp: `${sbpVal} mmHg` } : {}),
                    ...(dbpVal !== null ? { diastolic_bp: `${dbpVal} mmHg` } : {}),
                  },
                }),
                evolutionPoints: evolutionSeries.systolic_bp,
                evolutionColor: '#DC2626',
                actionLink: {
                  label: isFr ? 'Ouvrir Cardiovasculaire' : 'Open Cardiovascular',
                  onClick: () => onNavigate('cardiovascular'),
                },
              })
            }
          />

          {/* Resting Heart Rate */}
          <MetricCard
            title={t('measurements.types.resting_heart_rate')}
            value={rhrVal}
            unit="bpm"
            date={meas.resting_heart_rate?.latest?.measured_at}
            previousValue={meas.resting_heart_rate?.previous?.value}
            status={rhrVal !== null ? rhrEval.status : 'UNKNOWN'}
            referenceRange={rhrVal !== null ? (isFr ? rhrEval.labelFr : rhrEval.labelEn) : undefined}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'resting_heart_rate',
                  nameEn: 'Resting Heart Rate',
                  nameFr: 'Fréquence cardiaque au repos',
                  category: 'cardiovascular',
                  value: rhrVal,
                  unit: 'bpm',
                  date: meas.resting_heart_rate?.latest?.measured_at ?? null,
                  bands: RHR_BANDS,
                  referenceCitation: 'ESC / AHA Adult Resting Heart Rate Clinical Reference',
                  limitationsEn: 'Strongly influenced by sleep, stress, hydration, fever, caffeine, and endurance training status.',
                  limitationsFr: 'Influencée par le sommeil, le stress, l’hydratation, une infection, la caféine et le niveau d’endurance.',
                }),
                evolutionPoints: evolutionSeries.resting_heart_rate,
                evolutionColor: '#0D9488',
                actionLink: {
                  label: isFr ? 'Ouvrir Cardiovasculaire' : 'Open Cardiovascular',
                  onClick: () => onNavigate('cardiovascular'),
                },
              })
            }
          />

          {/* HbA1c */}
          <MetricCard
            title="HbA1c"
            value={hba1cVal}
            unit={hba1cUnit}
            date={labs.hba1c?.latest?.collected_at}
            previousValue={labs.hba1c?.previous?.value}
            status={hba1cVal !== null ? hba1cEval.status : 'UNKNOWN'}
            referenceRange={hba1cVal !== null ? (isFr ? hba1cEval.labelFr : hba1cEval.labelEn) : 'ADA: < 5.7%'}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'hba1c',
                  nameEn: 'Hemoglobin A1c (HbA1c)',
                  nameFr: 'Hémoglobine glyquée (HbA1c)',
                  category: 'glycemic_metabolic',
                  value: hba1cVal,
                  unit: hba1cUnit,
                  date: labs.hba1c?.latest?.collected_at ?? null,
                  bands: hba1cBands,
                  referenceCitation: 'ADA Standards of Care in Diabetes (2024)',
                  limitationsEn: 'Iron deficiency, hemoglobinopathies, or altered red blood cell turnover can bias HbA1c independently of average glycemia.',
                  limitationsFr: 'Une carence en fer, une anémie ou une hémoglobinopathie peuvent modifier l’HbA1c indépendamment de la glycémie moyenne.',
                }),
                evolutionPoints: evolutionSeries.hba1c,
                evolutionColor: '#9333EA',
                actionLink: {
                  label: isFr ? 'Ouvrir Résultats biologiques' : 'Open Laboratory Results',
                  onClick: () => onNavigate('labs'),
                },
              })
            }
          />

          {/* Fasting Glucose — FIXED: Evaluates its OWN ADA status & opens Fasting Glucose (NOT HOMA-IR!) */}
          <MetricCard
            title={isFr ? 'Glycémie à jeun' : 'Fasting Glucose'}
            value={glucoseVal}
            unit={glucoseUnit}
            date={labs.fasting_glucose?.latest?.collected_at}
            previousValue={labs.fasting_glucose?.previous?.value}
            status={glucoseVal !== null ? glucoseEval.status : 'UNKNOWN'}
            referenceRange={
              glucoseVal !== null
                ? isFr
                  ? glucoseEval.labelFr
                  : glucoseEval.labelEn
                : isFr
                  ? 'ADA : 3,9 – 5,5 mmol/L'
                  : 'ADA: 3.9–5.5 mmol/L'
            }
            confidence={glucoseVal !== null ? 'HIGH_CONFIDENCE' : 'INSUFFICIENT_DATA'}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'fasting_glucose',
                  nameEn: 'Fasting Blood Glucose',
                  nameFr: 'Glycémie à jeun',
                  category: 'glycemic_metabolic',
                  value: glucoseVal,
                  unit: glucoseUnit,
                  date: labs.fasting_glucose?.latest?.collected_at ?? null,
                  bands: glucoseBands,
                  referenceCitation: 'ADA Standards of Care in Diabetes (2024) — Fasting Plasma Glucose Criteria',
                  limitationsEn: 'Requires ≥ 8 hours fasting; a single abnormal reading is usually confirmed on a repeat lab sample alongside HbA1c.',
                  limitationsFr: 'Nécessite un jeûne d’au moins 8 heures ; une valeur isolée anormale est habituellement confirmée sur un contrôle avec l’HbA1c.',
                  inputsUsed: {
                    ...(glucoseVal !== null ? { fasting_glucose: `${glucoseVal} ${glucoseUnit}` } : {}),
                    ...(getInd('homa_ir')?.value ? { homa_ir: getInd('homa_ir')?.value } : {}),
                    ...(getInd('tyg')?.value ? { tyg: getInd('tyg')?.value } : {}),
                  },
                }),
                evolutionPoints: evolutionSeries.fasting_glucose,
                evolutionColor: '#E11D48',
                actionLink: {
                  label: isFr ? 'Ouvrir Résultats biologiques' : 'Open Laboratory Results',
                  onClick: () => onNavigate('labs'),
                },
              })
            }
          />

          {/* Lipid Profile */}
          <MetricCard
            title={t('labs.categories.lipid_profile')}
            value={lipidSummary}
            unit={labs.ldl_cholesterol?.latest?.unit ?? labs.hdl_cholesterol?.latest?.unit ?? ''}
            date={
              labs.ldl_cholesterol?.latest?.collected_at ??
              labs.hdl_cholesterol?.latest?.collected_at ??
              labs.triglycerides?.latest?.collected_at
            }
            status={
              ldlVal !== null
                ? ldlEval.status
                : getInd('non_hdl_cholesterol')?.status ?? (lipidSummary ? 'FAVORABLE' : 'UNKNOWN')
            }
            referenceRange={
              ldlVal !== null
                ? isFr
                  ? ldlEval.labelFr
                  : ldlEval.labelEn
                : getInd('non_hdl_cholesterol')?.value
                  ? `Non-HDL: ${getInd('non_hdl_cholesterol')?.value} mmol/L`
                  : undefined
            }
            confidence={ldlVal !== null ? 'HIGH_CONFIDENCE' : getInd('non_hdl_cholesterol')?.confidence}
            onClick={() =>
              setModalState({
                indicator: buildRawIndicatorSnapshot({
                  id: 'lipid_profile',
                  nameEn: 'Lipid Profile (LDL / HDL / Triglycerides)',
                  nameFr: 'Bilan lipidique (LDL / HDL / Triglycérides)',
                  category: 'lipid_cardiometabolic',
                  value: ldlVal,
                  unit: ldlUnit,
                  date:
                    labs.ldl_cholesterol?.latest?.collected_at ??
                    labs.hdl_cholesterol?.latest?.collected_at ??
                    labs.triglycerides?.latest?.collected_at ??
                    null,
                  bands: ldlBands,
                  referenceCitation: 'ESC/EAS (2019) Guidelines for the Management of Dyslipidaemias',
                  limitationsEn: 'Optimal LDL targets depend on overall cardiovascular risk (SCORE2, diabetes, blood pressure, smoking).',
                  limitationsFr: 'La cible de LDL dépend du risque cardiovasculaire global (SCORE2, diabète, tension artérielle, tabac).',
                  inputsUsed: {
                    ...(labs.ldl_cholesterol?.latest
                      ? { ldl_cholesterol: `${labs.ldl_cholesterol.latest.value} ${labs.ldl_cholesterol.latest.unit}` }
                      : {}),
                    ...(labs.hdl_cholesterol?.latest
                      ? { hdl_cholesterol: `${labs.hdl_cholesterol.latest.value} ${labs.hdl_cholesterol.latest.unit}` }
                      : {}),
                    ...(labs.triglycerides?.latest
                      ? { triglycerides: `${labs.triglycerides.latest.value} ${labs.triglycerides.latest.unit}` }
                      : {}),
                  },
                }),
                evolutionPoints: evolutionSeries.ldl_cholesterol,
                evolutionColor: '#EA580C',
                actionLink: {
                  label: isFr ? 'Ouvrir Résultats biologiques' : 'Open Laboratory Results',
                  onClick: () => onNavigate('labs'),
                },
              })
            }
          />

          {/* ESC SCORE2 */}
          <MetricCard
            title={score2Ind ? (isFr ? score2Ind.name_fr : score2Ind.name) : 'ESC SCORE2'}
            value={score2Ind?.value ?? null}
            unit={score2Ind?.unit ?? '%'}
            date={score2Ind?.observation_date}
            status={score2Ind?.status ?? 'UNKNOWN'}
            referenceRange={score2Ind ? (isFr ? score2Ind.status_label_fr : score2Ind.status_label_en) : undefined}
            confidence={score2Ind?.confidence}
            onClick={() =>
              score2Ind
                ? setModalState({
                    indicator: score2Ind,
                    actionLink: {
                      label: isFr ? 'Ouvrir Cardiovasculaire' : 'Open Cardiovascular',
                      onClick: () => onNavigate('cardiovascular'),
                    },
                  })
                : onNavigate('cardiovascular')
            }
          />
        </div>
      </section>

      {/* Quick-Access Interactive Evolution Hub directly on Overview */}
      <section className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-500">
            <TrendingUp className="h-4 w-4 text-teal-600" />
            {isFr
              ? 'Évolution rapide des paramètres clés (accès direct)'
              : 'Quick Evolution Hub — Key Physiological Parameters'}
          </div>
          <div className="flex flex-wrap gap-1.5">
            {quickChartOptions
              .filter((o) => evolutionSeries[o.key].length > 0)
              .map((o) => {
                const count = evolutionSeries[o.key].length;
                const isSelected = activeQuickChart.key === o.key;
                return (
                  <button
                    key={o.key}
                    type="button"
                    onClick={() => setSelectedQuickChart(o.key)}
                    className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold transition-colors ${
                      isSelected
                        ? 'bg-navy-900 text-white shadow-xs'
                        : 'border border-slate-200 bg-white text-slate-700 hover:border-teal-400 hover:text-teal-800'
                    }`}
                  >
                    <span>{o.label}</span>
                    <span
                      className={`rounded-full px-1.5 py-0.2 text-[10px] ${
                        isSelected ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-500'
                      }`}
                    >
                      {count}
                    </span>
                  </button>
                );
              })}
          </div>
        </div>

        <VariableEvolutionPanel
          title={activeQuickChart.label}
          unit={activeQuickChart.unit}
          points={evolutionSeries[activeQuickChart.key]}
          color={activeQuickChart.color}
        />
      </section>

      {/* Active Alerts & Missing Priority Data */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {/* Active Alerts */}
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between mb-3">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
              <AlertTriangle className="h-4 w-4 text-amber-600" />
              {t('overview.activeAlerts')} ({alerts.length})
            </h2>
            <button
              type="button"
              onClick={() => onNavigate('alerts')}
              className="text-xs font-semibold text-teal-700 hover:underline"
            >
              {t('overview.viewAll')}
            </button>
          </div>
          {alerts.length === 0 ? (
            <div className="flex items-center gap-2 rounded-lg bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-800">
              <CheckCircle2 className="h-4 w-4 shrink-0" />
              {t('overview.noActiveAlerts')}
            </div>
          ) : (
            <div className="space-y-2.5">
              {alerts.slice(0, 5).map((a) => (
                <div
                  key={a.id}
                  onClick={() => onNavigate('alerts')}
                  className="cursor-pointer rounded-lg border border-slate-200 p-3 hover:border-teal-400 transition-colors"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-slate-900">
                      {isFr ? a.title_fr : a.title_en}
                    </span>
                    <StatusBadge status={a.severity} />
                  </div>
                  <p className="mt-1 text-xs text-slate-600 line-clamp-2">
                    {isFr ? a.message_fr : a.message_en}
                  </p>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Missing Priority Data */}
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between mb-3">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
              <ClipboardList className="h-4 w-4 text-navy-700" />
              {t('overview.missingCritical')} ({missing.length})
            </h2>
            <button
              type="button"
              onClick={() => onNavigate('riskAssessment')}
              className="text-xs font-semibold text-teal-700 hover:underline"
            >
              {t('overview.viewAll')}
            </button>
          </div>
          {missing.length === 0 ? (
            <p className="text-xs text-emerald-700">{t('assessment.noIssues')}</p>
          ) : (
            <div className="space-y-2">
              {missing.slice(0, 5).map((m) => (
                <div
                  key={m.variable}
                  className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2.5 text-xs"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-900">
                      {formatClinicalLabel(m.variable)}
                    </span>
                    <span className="rounded-full bg-slate-200 px-2 py-0.5 text-[10px] font-semibold uppercase text-slate-700">
                      {m.priority}
                    </span>
                  </div>
                  <p className="mt-0.5 text-slate-600">{isFr ? m.reason_fr : m.reason_en}</p>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      <IndicatorDetailModal
        indicator={modalState?.indicator ?? null}
        evolutionPoints={modalState?.evolutionPoints}
        evolutionColor={modalState?.evolutionColor}
        actionLink={modalState?.actionLink}
        onClose={() => setModalState(null)}
      />
      <OnboardingWizard
        open={wizardOpen}
        onClose={() => setWizardOpen(false)}
        onCompleted={() => {
          qc.invalidateQueries();
        }}
      />
    </div>
  );
};
