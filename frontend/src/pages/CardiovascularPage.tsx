import React, { useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { HeartPulse, Info, PlusCircle, TrendingUp } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { AssessmentRecord, IndicatorSnapshotItem } from '../types/api';
import { MetricCard } from '../components/MetricCard';
import { IndicatorDetailModal } from '../components/IndicatorDetailModal';
import { PdfExportButton } from '../components/PdfExportButton';
import { VariableEvolutionPanel, type EvolutionPoint } from '../components/charts/VariableEvolutionPanel';

interface CardioProgressResponse {
  series: Record<
    string,
    {
      raw: Array<{ date: string; value: number }>;
      aggregated: Array<{ date: string; mean: number; smoothed?: number | null }>;
    }
  >;
  annotations: Array<{ date: string; title: string; event_type: string }>;
}

const CARDIO_METRICS: Array<{
  key: 'systolic_bp' | 'diastolic_bp' | 'resting_heart_rate' | 'vo2max';
  labelKey: string;
  unit: string;
  color: string;
  refLower?: number;
  refUpper?: number;
}> = [
  { key: 'systolic_bp', labelKey: 'cardio.sbp', unit: 'mmHg', color: '#DC2626', refLower: 90, refUpper: 120 },
  { key: 'diastolic_bp', labelKey: 'cardio.dbp', unit: 'mmHg', color: '#2563EB', refLower: 60, refUpper: 80 },
  { key: 'resting_heart_rate', labelKey: 'cardio.rhr', unit: 'bpm', color: '#0D9488', refLower: 50, refUpper: 80 },
  { key: 'vo2max', labelKey: 'cardio.vo2max', unit: 'mL/kg/min', color: '#0B1F3A' },
];

export const CardiovascularPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();

  const [sbp, setSbp] = useState('');
  const [dbp, setDbp] = useState('');
  const [rhr, setRhr] = useState('');
  const [vo2max, setVo2max] = useState('');
  const [measuredAt, setMeasuredAt] = useState(() => new Date().toISOString().slice(0, 16));
  const [conditions, setConditions] = useState('seated 5 min rest');
  const [selectedInd, setSelectedInd] = useState<IndicatorSnapshotItem | null>(null);
  const [selectedMetric, setSelectedMetric] = useState<
    'systolic_bp' | 'diastolic_bp' | 'resting_heart_rate' | 'vo2max'
  >('systolic_bp');

  const assessmentQ = useQuery({
    queryKey: ['assessment-latest'],
    queryFn: () => apiRequest<AssessmentRecord>('/assessment/latest'),
  });
  const progressQ = useQuery({
    queryKey: ['progress-cardio'],
    queryFn: () => apiRequest<CardioProgressResponse>('/progress/cardiovascular?granularity=daily'),
  });

  const logVitalsMut = useMutation({
    mutationFn: async () => {
      const iso = new Date(measuredAt).toISOString();
      const entries: Array<[string, string, string]> = [
        ['systolic_bp', sbp, 'mmHg'],
        ['diastolic_bp', dbp, 'mmHg'],
        ['resting_heart_rate', rhr, 'bpm'],
        ['vo2max', vo2max, 'mL/kg/min'],
      ];
      for (const [mtype, val, unit] of entries) {
        if (val.trim() !== '') {
          await apiRequest('/measurements', {
            method: 'POST',
            body: JSON.stringify({
              measurement_type: mtype,
              value: parseFloat(val),
              unit,
              measured_at: iso,
              source_category: 'PERSONAL',
              conditions: conditions || null,
            }),
          });
        }
      }
      await apiRequest('/assessment/run', { method: 'POST' });
    },
    onSuccess: () => {
      setSbp('');
      setDbp('');
      setRhr('');
      setVo2max('');
      qc.invalidateQueries({ queryKey: ['assessment-latest'] });
      qc.invalidateQueries({ queryKey: ['progress-cardio'] });
      qc.invalidateQueries({ queryKey: ['measurements-latest'] });
      qc.invalidateQueries({ queryKey: ['alerts-active'] });
    },
  });

  const snap = assessmentQ.data?.indicator_snapshot || {};
  const cardioIndIds = ['pulse_pressure', 'map_estimate', 'score2', 'score2_op'];
  const cardioInds = cardioIndIds
    .map((id) => snap[id])
    .filter((x): x is IndicatorSnapshotItem => Boolean(x));

  const series = progressQ.data?.series || {};

  const activeMetricDef = useMemo(() => {
    const requested = CARDIO_METRICS.find((m) => m.key === selectedMetric);
    if (requested && (series[requested.key]?.raw?.length || 0) > 0) return requested;
    const firstWithData = CARDIO_METRICS.find((m) => (series[m.key]?.raw?.length || 0) > 0);
    return firstWithData || CARDIO_METRICS[0];
  }, [selectedMetric, series]);

  const activePoints: EvolutionPoint[] = useMemo(() => {
    const raw = series[activeMetricDef.key]?.raw || [];
    return raw.map((pt) => ({
      date: pt.date,
      value: pt.value,
      unit: activeMetricDef.unit,
      refLower: activeMetricDef.refLower ?? null,
      refUpper: activeMetricDef.refUpper ?? null,
    }));
  }, [series, activeMetricDef]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">{t('cardio.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('cardio.subtitle')}</p>
        </div>
        <PdfExportButton
          section="cardiovascular"
          label={isFr ? 'Exporter PDF cardiovasculaire' : 'Export Cardiovascular PDF'}
        />
      </div>

      {/* ESC SCORE2 Scientific Applicability Notice */}
      <div className="flex items-start gap-2.5 rounded-xl border border-teal-200 bg-teal-50 p-3.5 text-xs text-teal-900">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-teal-700" />
        <span>{t('cardio.riskModelNotice')}</span>
      </div>

      {/* Quick Resting Vitals Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!sbp && !dbp && !rhr && !vo2max) return;
          logVitalsMut.mutate();
        }}
        className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4"
      >
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <HeartPulse className="h-4 w-4 text-rose-600" />
          {t('cardio.logVitals')}
        </h2>
        {logVitalsMut.isError && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            {(logVitalsMut.error as Error).message}
          </div>
        )}
        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
          <label className="text-xs font-medium text-slate-700">
            {t('cardio.sbp')}
            <input type="number" step="1" value={sbp} onChange={(e) => setSbp(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('cardio.dbp')}
            <input type="number" step="1" value={dbp} onChange={(e) => setDbp(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('cardio.rhr')}
            <input type="number" step="1" value={rhr} onChange={(e) => setRhr(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('cardio.vo2max')}
            <input type="number" step="0.1" value={vo2max} onChange={(e) => setVo2max(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('measurements.date')}
            <input type="datetime-local" value={measuredAt} onChange={(e) => setMeasuredAt(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('provenance.conditions')}
            <input type="text" value={conditions} onChange={(e) => setConditions(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
        </div>
        <div className="flex justify-end">
          <button
            type="submit"
            disabled={logVitalsMut.isPending}
            className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            <PlusCircle className="h-4 w-4" />
            {t('cardio.saveVitals')}
          </button>
        </div>
      </form>

      {/* Hemodynamic & ESC Risk Model Cards */}
      <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
        {cardioInds.map((ind) => (
          <MetricCard
            key={ind.indicator_id}
            title={isFr ? ind.name_fr : ind.name}
            value={ind.value}
            unit={ind.unit}
            date={ind.observation_date}
            status={ind.status}
            referenceRange={isFr ? ind.status_label_fr : ind.status_label_en}
            confidence={ind.confidence}
            onClick={() => setSelectedInd(ind)}
          />
        ))}
      </div>

      {/* Interactive Hemodynamic Evolution */}
      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-500">
            <TrendingUp className="h-4 w-4 text-teal-600" />
            {isFr ? 'Évolution hémodynamique & cardiovasculaire' : 'Hemodynamic & Cardiovascular Evolution'}
          </div>
          <div className="flex flex-wrap gap-1.5">
            {CARDIO_METRICS.map((m) => {
              const count = series[m.key]?.raw?.length || 0;
              const isSelected = activeMetricDef.key === m.key;
              return (
                <button
                  key={m.key}
                  type="button"
                  onClick={() => setSelectedMetric(m.key)}
                  className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold transition-colors ${
                    isSelected
                      ? 'bg-navy-900 text-white shadow-xs'
                      : 'border border-slate-200 bg-white text-slate-700 hover:border-teal-400 hover:text-teal-800'
                  }`}
                >
                  <span>{t(m.labelKey)}</span>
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
          title={t(activeMetricDef.labelKey)}
          unit={activeMetricDef.unit}
          points={activePoints}
          color={activeMetricDef.color}
        />
      </div>

      <IndicatorDetailModal indicator={selectedInd} onClose={() => setSelectedInd(null)} />
    </div>
  );
};

