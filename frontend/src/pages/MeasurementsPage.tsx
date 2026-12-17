import React, { useMemo, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { PlusCircle, Trash2, TrendingUp } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { MeasurementRecord } from '../types/api';
import { VariableEvolutionPanel } from '../components/charts/VariableEvolutionPanel';
import { PdfExportButton } from '../components/PdfExportButton';
import { formatDate, formatNumber } from '../i18n';

const MEASUREMENT_TYPES: Array<{ code: string; defaultUnit: string }> = [
  { code: 'weight', defaultUnit: 'kg' },
  { code: 'height', defaultUnit: 'cm' },
  { code: 'waist_circumference', defaultUnit: 'cm' },
  { code: 'hip_circumference', defaultUnit: 'cm' },
  { code: 'neck_circumference', defaultUnit: 'cm' },
  { code: 'chest_circumference', defaultUnit: 'cm' },
  { code: 'arm_circumference', defaultUnit: 'cm' },
  { code: 'thigh_circumference', defaultUnit: 'cm' },
  { code: 'calf_circumference', defaultUnit: 'cm' },
  { code: 'sagittal_abdominal_diameter', defaultUnit: 'cm' },
  { code: 'grip_strength', defaultUnit: 'kg' },
  { code: 'custom', defaultUnit: 'cm' },
];

export const MeasurementsPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();
  const chartRef = useRef<HTMLDivElement | null>(null);

  const [mType, setMType] = useState('weight');
  const [customLabel, setCustomLabel] = useState('');
  const [value, setValue] = useState('');
  const [unit, setUnit] = useState('kg');
  const [measuredAt, setMeasuredAt] = useState(() => new Date().toISOString().slice(0, 16));
  const [sourceCategory, setSourceCategory] = useState('PERSONAL');
  const [method, setMethod] = useState('');
  const [device, setDevice] = useState('');
  const [conditions, setConditions] = useState('');
  const [notes, setNotes] = useState('');
  const [filterType, setFilterType] = useState<string>('weight');

  const listQ = useQuery({
    queryKey: ['measurements-list', 'all'],
    queryFn: () => apiRequest<MeasurementRecord[]>('/measurements?limit=500'),
  });

  const createMut = useMutation({
    mutationFn: () =>
      apiRequest<MeasurementRecord>('/measurements', {
        method: 'POST',
        body: JSON.stringify({
          measurement_type: mType,
          custom_label: mType === 'custom' ? customLabel || null : null,
          value: parseFloat(value),
          unit,
          measured_at: new Date(measuredAt).toISOString(),
          source_category: sourceCategory,
          measurement_method: method || null,
          device_or_lab: device || null,
          conditions: conditions || null,
          notes: notes || null,
        }),
      }),
    onSuccess: () => {
      setValue('');
      setNotes('');
      qc.invalidateQueries({ queryKey: ['measurements-list'] });
      qc.invalidateQueries({ queryKey: ['measurements-latest'] });
    },
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) => apiRequest(`/measurements/${id}`, { method: 'DELETE' }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['measurements-list'] });
      qc.invalidateQueries({ queryKey: ['measurements-latest'] });
    },
  });

  const handleTypeChange = (nextType: string) => {
    setMType(nextType);
    const found = MEASUREMENT_TYPES.find((x) => x.code === nextType);
    if (found) setUnit(found.defaultUnit);
  };

  const allRows = listQ.data || [];
  const countsByType = useMemo(() => {
    const map: Record<string, number> = {};
    for (const r of allRows) {
      map[r.measurement_type] = (map[r.measurement_type] || 0) + 1;
    }
    return map;
  }, [allRows]);

  const rows = useMemo(
    () => (filterType === 'all' ? allRows : allRows.filter((r) => r.measurement_type === filterType)),
    [allRows, filterType]
  );

  const evolutionPoints = useMemo(
    () =>
      rows.map((r) => ({
        date: r.measured_at,
        value: r.value,
        unit: r.unit,
        context: [r.device_or_lab, r.conditions].filter(Boolean).join(' · ') || null,
      })),
    [rows]
  );

  const pillTypes = useMemo(() => {
    const base = MEASUREMENT_TYPES.map((m) => m.code);
    const extra = Object.keys(countsByType).filter((k) => !base.includes(k));
    const combined = [...base, ...extra];
    return combined.filter(
      (code) => (countsByType[code] || 0) > 0 || ['weight', 'waist_circumference', 'hip_circumference'].includes(code)
    );
  }, [countsByType]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">{t('measurements.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('measurements.subtitle')}</p>
        </div>
        <PdfExportButton
          section="measurements"
          label={isFr ? 'Exporter PDF — Mesures' : 'Export PDF — Measurements'}
        />
      </div>

      {/* Entry Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!value) return;
          createMut.mutate();
        }}
        className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4"
      >
        <h2 className="text-sm font-bold text-slate-900">{t('measurements.addTitle')}</h2>
        {createMut.isError && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            {(createMut.error as Error).message}
          </div>
        )}

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
          <label className="text-xs font-medium text-slate-700">
            {t('measurements.type')}
            <select
              value={mType}
              onChange={(e) => handleTypeChange(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              {MEASUREMENT_TYPES.map((mt) => (
                <option key={mt.code} value={mt.code}>
                  {t(`measurements.types.${mt.code}`)}
                </option>
              ))}
            </select>
          </label>

          {mType === 'custom' && (
            <label className="text-xs font-medium text-slate-700">
              {t('measurements.types.custom')}
              <input
                type="text"
                required
                value={customLabel}
                onChange={(e) => setCustomLabel(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </label>
          )}

          <label className="text-xs font-medium text-slate-700">
            {t('measurements.value')}
            <input
              type="number"
              step="any"
              required
              value={value}
              onChange={(e) => setValue(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('measurements.unit')}
            <input
              type="text"
              required
              value={unit}
              onChange={(e) => setUnit(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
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
            {t('provenance.sourceCategory')}
            <select
              value={sourceCategory}
              onChange={(e) => setSourceCategory(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="PERSONAL">{t('provenance.PERSONAL')}</option>
              <option value="MEDICAL">{t('provenance.MEDICAL')}</option>
              <option value="DEVICE">{t('provenance.DEVICE')}</option>
              <option value="IMPORTED">{t('provenance.IMPORTED')}</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('provenance.method')}
            <input
              type="text"
              placeholder="e.g. non-elastic tape"
              value={method}
              onChange={(e) => setMethod(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('provenance.deviceOrLab')}
            <input
              type="text"
              placeholder="e.g. RENPHO MorphoScan"
              value={device}
              onChange={(e) => setDevice(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('provenance.conditions')}
            <input
              type="text"
              placeholder="e.g. morning fasted"
              value={conditions}
              onChange={(e) => setConditions(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700 sm:col-span-2 lg:col-span-4">
            {t('provenance.notes')}
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={createMut.isPending}
            className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            <PlusCircle className="h-4 w-4" />
            {t('measurements.save')}
          </button>
        </div>
      </form>

      {/* Filter & Trend Chart */}
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => setFilterType('all')}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
            filterType === 'all'
              ? 'bg-navy-900 text-white'
              : 'bg-white border border-slate-200 text-slate-700 hover:bg-slate-50'
          }`}
        >
          {t('overview.viewAll')} ({allRows.length})
        </button>
        {pillTypes.map((code) => (
          <button
            key={code}
            type="button"
            onClick={() => setFilterType(code)}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
              filterType === code
                ? 'bg-teal-700 text-white'
                : 'bg-white border border-slate-200 text-slate-700 hover:bg-slate-50'
            }`}
          >
            {t(`measurements.types.${code}`, { defaultValue: code.replace(/_/g, ' ') })}
            {countsByType[code] ? ` (${countsByType[code]})` : ''}
          </button>
        ))}
      </div>

      {filterType !== 'all' && (
        <div ref={chartRef}>
          <VariableEvolutionPanel
            title={t(`measurements.types.${filterType}`, { defaultValue: filterType.replace(/_/g, ' ') })}
            unit={rows[0]?.unit || ''}
            points={evolutionPoints}
          />
        </div>
      )}

      {/* History Table */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-bold text-slate-900">
            {t('measurements.historyTitle')} ({rows.length})
          </h2>
          <span className="text-[11px] text-slate-500">
            {isFr
              ? 'Cliquez sur une mesure pour afficher son graphique d’évolution'
              : 'Click any measurement to view its evolution chart'}
          </span>
        </div>
        {rows.length === 0 ? (
          <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 text-slate-500">
                <tr>
                  <th className="py-2 pr-3">{t('measurements.date')}</th>
                  <th className="py-2 pr-3">{t('measurements.type')}</th>
                  <th className="py-2 pr-3">{t('measurements.value')}</th>
                  <th className="py-2 pr-3">{t('provenance.sourceCategory')}</th>
                  <th className="py-2 pr-3">{t('provenance.deviceOrLab')}</th>
                  <th className="py-2 pr-3">{t('provenance.conditions')}</th>
                  <th className="py-2 text-right">{t('common.delete')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-50/80">
                    <td className="py-2 pr-3 whitespace-nowrap text-slate-700">
                      {formatDate(r.measured_at, true)}
                    </td>
                    <td className="py-2 pr-3 font-medium text-slate-900">
                      <button
                        type="button"
                        onClick={() => {
                          setFilterType(r.measurement_type);
                          chartRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                        }}
                        className="inline-flex items-center gap-1 text-left font-semibold text-navy-900 hover:text-teal-700 hover:underline"
                      >
                        <TrendingUp className="h-3.5 w-3.5 text-teal-600 shrink-0" />
                        {r.custom_label ||
                          t(`measurements.types.${r.measurement_type}`, { defaultValue: r.measurement_type })}
                      </button>
                    </td>
                    <td className="py-2 pr-3 font-bold text-navy-900">
                      {formatNumber(r.value, 2)} {r.unit}
                    </td>
                    <td className="py-2 pr-3 text-slate-600">{r.source_category}</td>
                    <td className="py-2 pr-3 text-slate-600">{r.device_or_lab || '—'}</td>
                    <td className="py-2 pr-3 text-slate-500">{r.conditions || '—'}</td>
                    <td className="py-2 text-right">
                      <button
                        type="button"
                        onClick={() => deleteMut.mutate(r.id)}
                        className="rounded p-1 text-slate-400 hover:bg-red-50 hover:text-red-600"
                        title={t('common.delete')}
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
