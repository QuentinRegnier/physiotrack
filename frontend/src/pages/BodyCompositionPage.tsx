import React, { useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { AlertCircle, PlusCircle, Trash2, TrendingUp } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { BodyCompositionRecord } from '../types/api';
import { formatClinicalLabel, formatDate, formatNumber } from '../i18n';
import { PdfExportButton } from '../components/PdfExportButton';
import { VariableEvolutionPanel } from '../components/charts/VariableEvolutionPanel';

const METHODS = [
  'renpho_morphoscan_base',
  'bia_other',
  'dxa',
  'mri',
  'ct',
  'air_displacement_plethysmography',
  'skinfold',
  'ultrasound',
  'unknown',
];

const BC_METRICS: Array<{
  key: keyof BodyCompositionRecord;
  labelKey: string;
  unit: string;
  color: string;
}> = [
  { key: 'body_fat_percentage', labelKey: 'bodyComp.bodyFatPct', unit: '%', color: '#D97706' },
  { key: 'fat_mass_kg', labelKey: 'bodyComp.fatMass', unit: 'kg', color: '#EA580C' },
  { key: 'fat_free_mass_kg', labelKey: 'bodyComp.fatFreeMass', unit: 'kg', color: '#059669' },
  { key: 'skeletal_muscle_mass_kg', labelKey: 'bodyComp.smm', unit: 'kg', color: '#0D9488' },
  { key: 'total_body_mass_kg', labelKey: 'bodyComp.totalMass', unit: 'kg', color: '#0F2342' },
  { key: 'lean_mass_kg', labelKey: 'bodyComp.leanMass', unit: 'kg', color: '#10B981' },
  { key: 'appendicular_lean_mass_kg', labelKey: 'bodyComp.alm', unit: 'kg', color: '#0284C7' },
  { key: 'visceral_adipose_estimate', labelKey: 'bodyComp.visceral', unit: '', color: '#DC2626' },
  { key: 'total_body_water_pct', labelKey: 'bodyComp.waterPct', unit: '%', color: '#2563EB' },
  { key: 'bone_mass_kg', labelKey: 'bodyComp.boneMass', unit: 'kg', color: '#64748B' },
  { key: 'phase_angle_deg', labelKey: 'bodyComp.phaseAngle', unit: '°', color: '#7C3AED' },
];

export const BodyCompositionPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();

  const [measuredAt, setMeasuredAt] = useState(() => new Date().toISOString().slice(0, 16));
  const [methodType, setMethodType] = useState('renpho_morphoscan_base');
  const [device, setDevice] = useState('RENPHO MorphoScan Base');
  const [conditions, setConditions] = useState('');
  const [totalMass, setTotalMass] = useState('');
  const [bfPct, setBfPct] = useState('');
  const [fatMass, setFatMass] = useState('');
  const [ffm, setFfm] = useState('');
  const [leanMass, setLeanMass] = useState('');
  const [smm, setSmm] = useState('');
  const [alm, setAlm] = useState('');
  const [visceral, setVisceral] = useState('');
  const [visceralUnit, setVisceralUnit] = useState('index');
  const [waterPct, setWaterPct] = useState('');
  const [boneMass, setBoneMass] = useState('');
  const [phaseAngle, setPhaseAngle] = useState('');
  const [notes, setNotes] = useState('');
  const [selectedMetricKey, setSelectedMetricKey] = useState<keyof BodyCompositionRecord | null>(null);

  const listQ = useQuery({
    queryKey: ['bodycomp-list'],
    queryFn: () => apiRequest<BodyCompositionRecord[]>('/body-composition?limit=200'),
  });

  const progressQ = useQuery({
    queryKey: ['progress-bodycomp-deltas'],
    queryFn: () =>
      apiRequest<{ deltas: Record<string, unknown> }>('/progress/body-composition'),
  });

  const numOrNull = (s: string) => (s.trim() === '' ? null : parseFloat(s));

  const createMut = useMutation({
    mutationFn: () => {
      const isClinical = ['dxa', 'mri', 'ct', 'air_displacement_plethysmography'].includes(methodType);
      return apiRequest<BodyCompositionRecord>('/body-composition', {
        method: 'POST',
        body: JSON.stringify({
          measured_at: new Date(measuredAt).toISOString(),
          method_type: methodType,
          origin_kind: isClinical ? 'clinically_measured' : 'device_estimate',
          source_category: isClinical ? 'MEDICAL' : 'DEVICE',
          device_or_lab: device || null,
          conditions: conditions || null,
          notes: notes || null,
          total_body_mass_kg: numOrNull(totalMass),
          body_fat_percentage: numOrNull(bfPct),
          fat_mass_kg: numOrNull(fatMass),
          fat_free_mass_kg: numOrNull(ffm),
          lean_mass_kg: numOrNull(leanMass),
          skeletal_muscle_mass_kg: numOrNull(smm),
          appendicular_lean_mass_kg: numOrNull(alm),
          visceral_adipose_estimate: numOrNull(visceral),
          visceral_adipose_unit: visceral ? visceralUnit : null,
          total_body_water_pct: numOrNull(waterPct),
          bone_mass_kg: numOrNull(boneMass),
          phase_angle_deg: numOrNull(phaseAngle),
        }),
      });
    },
    onSuccess: () => {
      setTotalMass('');
      setBfPct('');
      setFatMass('');
      setFfm('');
      setLeanMass('');
      setSmm('');
      setAlm('');
      setVisceral('');
      setWaterPct('');
      setBoneMass('');
      setPhaseAngle('');
      setNotes('');
      qc.invalidateQueries({ queryKey: ['bodycomp-list'] });
      qc.invalidateQueries({ queryKey: ['bodycomp-latest'] });
      qc.invalidateQueries({ queryKey: ['progress-bodycomp-deltas'] });
    },
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) => apiRequest(`/body-composition/${id}`, { method: 'DELETE' }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['bodycomp-list'] });
      qc.invalidateQueries({ queryKey: ['bodycomp-latest'] });
      qc.invalidateQueries({ queryKey: ['progress-bodycomp-deltas'] });
    },
  });

  const rows = listQ.data || [];
  const deltas = progressQ.data?.deltas as Record<string, unknown> | undefined;

  const availableMetrics = useMemo(() => {
    return BC_METRICS.map((m) => ({
      ...m,
      count: rows.filter((r) => typeof r[m.key] === 'number').length,
    })).filter((m) => m.count > 0);
  }, [rows]);

  const activeMetric = useMemo(() => {
    if (selectedMetricKey) {
      const found = availableMetrics.find((m) => m.key === selectedMetricKey);
      if (found) return found;
    }
    return availableMetrics[0] || null;
  }, [selectedMetricKey, availableMetrics]);

  const activeMetricPoints = useMemo(() => {
    if (!activeMetric) return [];
    return rows
      .filter((r) => typeof r[activeMetric.key] === 'number')
      .map((r) => ({
        date: r.measured_at,
        value: r[activeMetric.key] as number,
        unit:
          activeMetric.key === 'visceral_adipose_estimate'
            ? r.visceral_adipose_unit || ''
            : activeMetric.unit,
        context: t(`bodyComp.methods.${r.method_type}`, { defaultValue: r.method_type }),
      }));
  }, [rows, activeMetric, t]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">{t('bodyComp.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('bodyComp.subtitle')}</p>
        </div>
        <PdfExportButton
          section="body_composition"
          label={isFr ? 'Exporter PDF — Composition' : 'Export PDF — Body Comp'}
        />
      </div>

      {/* Explicit BIA Scientific Caveat Banner */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-950">
        <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" />
        <div>
          <div className="font-bold">{t('bodyComp.biaBannerTitle')}</div>
          <p className="mt-0.5 leading-relaxed">{t('bodyComp.biaBannerBody')}</p>
        </div>
      </div>

      {/* Interactive Metric Evolution Panel */}
      {availableMetrics.length > 0 && activeMetric && (
        <div className="space-y-3">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs space-y-2">
            <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-slate-600">
              <TrendingUp className="h-3.5 w-3.5 text-teal-600" />
              {isFr ? 'Évolution par paramètre corporel' : 'Evolution by body-composition metric'}
            </div>
            <div className="flex flex-wrap gap-1.5">
              {availableMetrics.map((m) => (
                <button
                  key={m.key}
                  type="button"
                  onClick={() => setSelectedMetricKey(m.key)}
                  className={`rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-colors ${
                    activeMetric.key === m.key
                      ? 'bg-navy-900 text-white'
                      : 'border border-slate-200 bg-slate-50 text-slate-700 hover:border-teal-400'
                  }`}
                >
                  {t(m.labelKey)} ({m.count})
                </button>
              ))}
            </div>
          </div>

          <VariableEvolutionPanel
            title={t(activeMetric.labelKey)}
            unit={activeMetric.unit}
            points={activeMetricPoints}
            color={activeMetric.color}
          />
        </div>
      )}

      {/* Longitudinal Deltas Card */}
      {deltas && deltas.available === true && (
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-bold text-slate-900 mb-3">{t('bodyComp.deltasTitle')}</h2>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {Object.entries((deltas.deltas as Record<string, number | null>) || {}).map(([k, v]) => (
              <div key={k} className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <div className="text-[11px] text-slate-500">{formatClinicalLabel(k)}</div>
                <div className="mt-0.5 text-lg font-bold text-navy-900">
                  {v === null || v === undefined ? '—' : `${v > 0 ? '+' : ''}${formatNumber(v, 2)}`}
                </div>
              </div>
            ))}
          </div>
          {deltas.method_mismatch_warning === true && (
            <p className="mt-2.5 text-xs text-amber-800">
              ⚠ {isFr
                ? 'Méthodes de mesure mixtes détectées entre la première et la dernière évaluation (ex. BIA vs DXA).'
                : 'Mixed measurement methods detected between earliest and latest assessments (e.g., BIA vs DXA).'}
            </p>
          )}
        </section>
      )}

      {/* Entry Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          createMut.mutate();
        }}
        className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4"
      >
        <h2 className="text-sm font-bold text-slate-900">{t('bodyComp.addTitle')}</h2>
        {createMut.isError && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            {(createMut.error as Error).message}
          </div>
        )}

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
          <label className="text-xs font-medium text-slate-700 sm:col-span-2">
            {t('bodyComp.method')}
            <select
              value={methodType}
              onChange={(e) => setMethodType(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              {METHODS.map((m) => (
                <option key={m} value={m}>
                  {t(`bodyComp.methods.${m}`)}
                </option>
              ))}
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('measurements.date')}
            <input
              type="datetime-local"
              required
              value={measuredAt}
              onChange={(e) => setMeasuredAt(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('provenance.deviceOrLab')}
            <input
              type="text"
              value={device}
              onChange={(e) => setDevice(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.totalMass')}
            <input type="number" step="0.1" value={totalMass} onChange={(e) => setTotalMass(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.bodyFatPct')}
            <input type="number" step="0.1" value={bfPct} onChange={(e) => setBfPct(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.fatMass')}
            <input type="number" step="0.1" value={fatMass} onChange={(e) => setFatMass(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.fatFreeMass')}
            <input type="number" step="0.1" value={ffm} onChange={(e) => setFfm(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.leanMass')}
            <input type="number" step="0.1" value={leanMass} onChange={(e) => setLeanMass(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.smm')}
            <input type="number" step="0.1" value={smm} onChange={(e) => setSmm(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.alm')}
            <input type="number" step="0.1" value={alm} onChange={(e) => setAlm(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.visceral')}
            <input type="number" step="0.1" value={visceral} onChange={(e) => setVisceral(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.visceralUnit')}
            <input type="text" value={visceralUnit} onChange={(e) => setVisceralUnit(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.waterPct')}
            <input type="number" step="0.1" value={waterPct} onChange={(e) => setWaterPct(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.boneMass')}
            <input type="number" step="0.1" value={boneMass} onChange={(e) => setBoneMass(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('bodyComp.phaseAngle')}
            <input type="number" step="0.1" value={phaseAngle} onChange={(e) => setPhaseAngle(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700 sm:col-span-2">
            {t('provenance.conditions')}
            <input type="text" placeholder="e.g. morning fasted, post-void" value={conditions} onChange={(e) => setConditions(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
          <label className="text-xs font-medium text-slate-700 sm:col-span-2">
            {t('provenance.notes')}
            <input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </label>
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={createMut.isPending}
            className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            <PlusCircle className="h-4 w-4" />
            {t('bodyComp.save')}
          </button>
        </div>
      </form>

      {/* History Table */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <h2 className="text-sm font-bold text-slate-900 mb-3">
          {t('measurements.historyTitle')} ({rows.length})
        </h2>
        {rows.length === 0 ? (
          <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 text-slate-500">
                <tr>
                  <th className="py-2 pr-3">{t('measurements.date')}</th>
                  <th className="py-2 pr-3">{t('bodyComp.method')}</th>
                  <th className="py-2 pr-3">Mass (kg)</th>
                  <th className="py-2 pr-3">BF %</th>
                  <th className="py-2 pr-3">FM (kg)</th>
                  <th className="py-2 pr-3">FFM (kg)</th>
                  <th className="py-2 pr-3">SMM (kg)</th>
                  <th className="py-2 pr-3">VAT</th>
                  <th className="py-2 text-right">{t('common.delete')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((r) => (
                  <tr key={r.id}>
                    <td className="py-2 pr-3 whitespace-nowrap">{formatDate(r.measured_at, true)}</td>
                    <td className="py-2 pr-3 font-medium">
                      {t(`bodyComp.methods.${r.method_type}`, { defaultValue: r.method_type })}
                    </td>
                    <td className="py-2 pr-3">{r.total_body_mass_kg ?? '—'}</td>
                    <td className="py-2 pr-3 font-semibold text-navy-900">{r.body_fat_percentage ?? '—'}</td>
                    <td className="py-2 pr-3">{r.fat_mass_kg ?? '—'}</td>
                    <td className="py-2 pr-3">{r.fat_free_mass_kg ?? r.lean_mass_kg ?? '—'}</td>
                    <td className="py-2 pr-3">{r.skeletal_muscle_mass_kg ?? '—'}</td>
                    <td className="py-2 pr-3">
                      {r.visceral_adipose_estimate !== null
                        ? `${r.visceral_adipose_estimate} ${r.visceral_adipose_unit || ''}`
                        : '—'}
                    </td>
                    <td className="py-2 text-right">
                      <button
                        type="button"
                        onClick={() => deleteMut.mutate(r.id)}
                        className="rounded p-1 text-slate-400 hover:bg-red-50 hover:text-red-600"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
};
