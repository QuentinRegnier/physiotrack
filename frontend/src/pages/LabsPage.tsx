import React, { useMemo, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { FlaskConical, Info, PlusCircle, Trash2, TrendingUp } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { LabResultRecord } from '../types/api';
import { formatClinicalLabel, formatDate, formatNumber } from '../i18n';
import { PdfExportButton } from '../components/PdfExportButton';
import { VariableEvolutionPanel } from '../components/charts/VariableEvolutionPanel';

const DEFAULT_UNITS: Record<string, string> = {
  // Hematology
  rbc: '10^12/L',
  hemoglobin: 'g/dL',
  hematocrit: '%',
  mcv: 'fL',
  mch: 'pg',
  mchc: 'g/dL',
  rdw: '%',
  wbc: '10^9/L',
  neutrophils: '10^9/L',
  eosinophils: '10^9/L',
  basophils: '10^9/L',
  lymphocytes: '10^9/L',
  monocytes: '10^9/L',
  platelets: '10^9/L',
  immature_granulocytes: '10^9/L',
  nrbc: '10^9/L',
  // Glycemic & Metabolic
  fasting_glucose: 'mmol/L',
  hba1c: '%',
  fasting_insulin: 'µIU/mL',
  c_peptide: 'ng/mL',
  fructosamine: 'µmol/L',
  // Lipid Profile
  total_cholesterol: 'mmol/L',
  ldl_cholesterol: 'mmol/L',
  hdl_cholesterol: 'mmol/L',
  triglycerides: 'mmol/L',
  non_hdl_cholesterol: 'mmol/L',
  apob: 'g/L',
  apoa1: 'g/L',
  lipoprotein_a: 'nmol/L',
  // Renal
  creatinine: 'µmol/L',
  egfr: 'mL/min/1.73m²',
  cystatin_c: 'mg/L',
  urinary_albumin: 'mg/L',
  urinary_creatinine: 'mmol/L',
  uacr: 'mg/g',
  urea: 'mmol/L',
  // Hepatic
  alt: 'U/L',
  ast: 'U/L',
  ggt: 'U/L',
  alkaline_phosphatase: 'U/L',
  bilirubin_total: 'µmol/L',
  bilirubin_direct: 'µmol/L',
  albumin: 'g/L',
  // Inflammation
  crp_standard: 'mg/L',
  hs_crp: 'mg/L',
  esr: 'mm/h',
  // Other
  uric_acid: 'µmol/L',
  sodium: 'mmol/L',
  potassium: 'mmol/L',
  chloride: 'mmol/L',
  calcium: 'mmol/L',
  magnesium: 'mmol/L',
  phosphate: 'mmol/L',
  ferritin: 'µg/L',
  tsh: 'mIU/L',
  free_t4: 'pmol/L',
  vitamin_d: 'nmol/L',
};

const PANEL_ORDER = [
  'glycemic_metabolic',
  'lipid_profile',
  'renal',
  'hepatic',
  'inflammation',
  'hematology',
  'other',
];

export const LabsPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();
  const evolutionRef = useRef<HTMLDivElement | null>(null);

  const [category, setCategory] = useState('glycemic_metabolic');
  const [markerCode, setMarkerCode] = useState('hba1c');
  const [value, setValue] = useState('');
  const [unit, setUnit] = useState('%');
  const [refLow, setRefLow] = useState('');
  const [refHigh, setRefHigh] = useState('');
  const [labName, setLabName] = useState('');
  const [collectedAt, setCollectedAt] = useState(() => new Date().toISOString().slice(0, 16));
  const [fasting, setFasting] = useState('yes');
  const [methodology, setMethodology] = useState('');
  const [notes, setNotes] = useState('');
  const [filterCat, setFilterCat] = useState('all');
  const [selectedMarker, setSelectedMarker] = useState<string | null>(null);

  const catalogQ = useQuery({
    queryKey: ['labs-catalog'],
    queryFn: () => apiRequest<Record<string, string[]>>('/labs/catalog'),
  });

  const labsQ = useQuery({
    queryKey: ['labs-list', 'all'],
    queryFn: () => apiRequest<LabResultRecord[]>('/labs?limit=500'),
  });

  const createMut = useMutation({
    mutationFn: () =>
      apiRequest<LabResultRecord>('/labs', {
        method: 'POST',
        body: JSON.stringify({
          category,
          marker_code: markerCode,
          value: parseFloat(value),
          unit,
          ref_lower: refLow ? parseFloat(refLow) : null,
          ref_upper: refHigh ? parseFloat(refHigh) : null,
          laboratory_name: labName || null,
          collected_at: new Date(collectedAt).toISOString(),
          fasting_status: fasting,
          methodology: methodology || null,
          notes: notes || null,
        }),
      }),
    onSuccess: () => {
      setValue('');
      setNotes('');
      setSelectedMarker(markerCode);
      qc.invalidateQueries({ queryKey: ['labs-list'] });
      qc.invalidateQueries({ queryKey: ['labs-latest'] });
    },
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) => apiRequest(`/labs/${id}`, { method: 'DELETE' }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['labs-list'] });
      qc.invalidateQueries({ queryKey: ['labs-latest'] });
    },
  });

  const catalog = catalogQ.data || {};
  const availableMarkers = catalog[category] || [markerCode];

  const handleCategoryChange = (nextCat: string) => {
    setCategory(nextCat);
    const list = catalog[nextCat] || [];
    if (list.length > 0) {
      setMarkerCode(list[0]);
      setUnit(DEFAULT_UNITS[list[0]] || 'mg/dL');
    }
  };

  const handleMarkerChange = (nextMarker: string) => {
    setMarkerCode(nextMarker);
    setUnit(DEFAULT_UNITS[nextMarker] || unit);
  };

  const allRows = labsQ.data || [];
  const rows = useMemo(
    () => (filterCat === 'all' ? allRows : allRows.filter((r) => r.category === filterCat)),
    [allRows, filterCat]
  );

  const recordedMarkers = useMemo(() => {
    const counts = new Map<string, number>();
    for (const r of rows) {
      counts.set(r.marker_code, (counts.get(r.marker_code) || 0) + 1);
    }
    return Array.from(counts.entries())
      .map(([code, count]) => ({ code, count, label: formatClinicalLabel(code) }))
      .sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
  }, [rows, i18n.language]);

  const activeMarker = useMemo(() => {
    if (selectedMarker && allRows.some((r) => r.marker_code === selectedMarker)) {
      return selectedMarker;
    }
    return recordedMarkers[0]?.code || null;
  }, [selectedMarker, allRows, recordedMarkers]);

  const activeMarkerPoints = useMemo(() => {
    if (!activeMarker) return [];
    return allRows
      .filter((r) => r.marker_code === activeMarker)
      .map((r) => ({
        date: r.collected_at,
        value: r.value,
        unit: r.unit,
        refLower: r.ref_lower,
        refUpper: r.ref_upper,
        context: r.laboratory_name || null,
      }));
  }, [allRows, activeMarker]);

  const focusMarkerChart = (code: string) => {
    setSelectedMarker(code);
    evolutionRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">{t('labs.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('labs.subtitle')}</p>
        </div>
        <PdfExportButton
          section="labs"
          label={isFr ? 'Exporter PDF — Résultats biologiques' : 'Export PDF — Lab Results'}
        />
      </div>

      {/* Explicit Standard CRP vs hs-CRP Notice */}
      <div className="flex items-start gap-2.5 rounded-xl border border-teal-200 bg-teal-50 p-3.5 text-xs text-teal-900">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-teal-700" />
        <span>{t('labs.crpNotice')}</span>
      </div>

      {/* Add Lab Result Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!value) return;
          createMut.mutate();
        }}
        className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4"
      >
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <FlaskConical className="h-4 w-4 text-teal-600" />
          {t('labs.addTitle')}
        </h2>
        {createMut.isError && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            {(createMut.error as Error).message}
          </div>
        )}

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
          <label className="text-xs font-medium text-slate-700">
            {t('labs.category')}
            <select
              value={category}
              onChange={(e) => handleCategoryChange(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              {PANEL_ORDER.map((cat) => (
                <option key={cat} value={cat}>
                  {t(`labs.categories.${cat}`)}
                </option>
              ))}
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('labs.marker')}
            <select
              value={markerCode}
              onChange={(e) => handleMarkerChange(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              {availableMarkers.map((m) => (
                <option key={m} value={m}>
                  {formatClinicalLabel(m)}
                </option>
              ))}
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('labs.value')}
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
            {t('labs.unit')}
            <input
              type="text"
              required
              value={unit}
              onChange={(e) => setUnit(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('labs.date')}
            <input
              type="datetime-local"
              required
              value={collectedAt}
              onChange={(e) => setCollectedAt(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('labs.fasting')}
            <select
              value={fasting}
              onChange={(e) => setFasting(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="yes">{t('discrete.yes')}</option>
              <option value="no">{t('discrete.no')}</option>
              <option value="unknown">{t('discrete.unknown')}</option>
              <option value="not_provided">{t('discrete.not_provided')}</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('labs.refLow')}
            <input
              type="number"
              step="any"
              value={refLow}
              onChange={(e) => setRefLow(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('labs.refHigh')}
            <input
              type="number"
              step="any"
              value={refHigh}
              onChange={(e) => setRefHigh(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700 sm:col-span-2">
            {t('labs.labName')}
            <input
              type="text"
              value={labName}
              onChange={(e) => setLabName(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('labs.methodology')}
            <input
              type="text"
              value={methodology}
              onChange={(e) => setMethodology(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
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
            {t('labs.save')}
          </button>
        </div>
      </form>

      {/* Panel Filter Pills */}
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => setFilterCat('all')}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
            filterCat === 'all' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          {t('overview.viewAll')}
        </button>
        {PANEL_ORDER.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => setFilterCat(cat)}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
              filterCat === cat ? 'bg-teal-700 text-white' : 'bg-white border border-slate-200 text-slate-700'
            }`}
          >
            {t(`labs.categories.${cat}`)}
          </button>
        ))}
      </div>

      {/* Biomarker Evolution Selector & Chart */}
      {recordedMarkers.length > 0 && (
        <div ref={evolutionRef} className="space-y-3">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-slate-600">
                <TrendingUp className="h-3.5 w-3.5 text-teal-600" />
                {isFr
                  ? 'Évolution par biomarqueur (cliquez pour visualiser)'
                  : 'Evolution by biomarker (click to inspect)'}
              </span>
              <span className="text-[11px] text-slate-400">
                {recordedMarkers.length}{' '}
                {recordedMarkers.length > 1
                  ? isFr
                    ? 'biomarqueurs suivis'
                    : 'tracked biomarkers'
                  : isFr
                    ? 'biomarqueur suivi'
                    : 'tracked biomarker'}
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {recordedMarkers.map((m) => (
                <button
                  key={m.code}
                  type="button"
                  onClick={() => setSelectedMarker(m.code)}
                  className={`rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-colors ${
                    activeMarker === m.code
                      ? 'bg-navy-900 text-white shadow-2xs'
                      : 'border border-slate-200 bg-slate-50 text-slate-700 hover:border-teal-400 hover:bg-teal-50/50'
                  }`}
                >
                  {m.label}{' '}
                  <span
                    className={`ml-1 rounded-full px-1.5 py-0.5 text-[10px] ${
                      activeMarker === m.code
                        ? 'bg-white/20 text-white'
                        : 'bg-slate-200/80 text-slate-600'
                    }`}
                  >
                    {m.count}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {activeMarker && (
            <VariableEvolutionPanel
              title={formatClinicalLabel(activeMarker)}
              points={activeMarkerPoints}
              color="#0D9488"
            />
          )}
        </div>
      )}

      {/* Results Table */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-bold text-slate-900">
            {t('labs.title')} ({rows.length})
          </h2>
          <span className="text-[11px] text-slate-500">
            {isFr
              ? 'Cliquez sur un biomarqueur pour afficher sa courbe d’évolution'
              : 'Click any biomarker to view its evolution chart'}
          </span>
        </div>
        {rows.length === 0 ? (
          <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 text-slate-500">
                <tr>
                  <th className="py-2 pr-3">{t('labs.date')}</th>
                  <th className="py-2 pr-3">{t('labs.category')}</th>
                  <th className="py-2 pr-3">{t('labs.marker')}</th>
                  <th className="py-2 pr-3">{t('labs.value')}</th>
                  <th className="py-2 pr-3">{t('labs.labRef')}</th>
                  <th className="py-2 pr-3">{t('labs.fasting')}</th>
                  <th className="py-2 pr-3">{t('labs.labName')}</th>
                  <th className="py-2 text-right">{t('common.delete')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((r) => (
                  <tr
                    key={r.id}
                    className={
                      activeMarker === r.marker_code ? 'bg-teal-50/40' : 'hover:bg-slate-50/80'
                    }
                  >
                    <td className="py-2 pr-3 whitespace-nowrap">{formatDate(r.collected_at, true)}</td>
                    <td className="py-2 pr-3 text-slate-600">{t(`labs.categories.${r.category}`, { defaultValue: r.category })}</td>
                    <td className="py-2 pr-3 font-semibold text-slate-900">
                      <button
                        type="button"
                        onClick={() => focusMarkerChart(r.marker_code)}
                        className="inline-flex items-center gap-1.5 text-left font-semibold text-navy-900 hover:text-teal-700 hover:underline"
                      >
                        <TrendingUp className="h-3.5 w-3.5 text-teal-600 shrink-0" />
                        {formatClinicalLabel(r.marker_code)}
                      </button>
                    </td>
                    <td className="py-2 pr-3 font-bold text-navy-900">
                      {formatNumber(r.value, 3)} {r.unit}
                    </td>
                    <td className="py-2 pr-3 text-slate-500">
                      {r.ref_lower !== null || r.ref_upper !== null
                        ? `${r.ref_lower ?? '—'} – ${r.ref_upper ?? '—'}`
                        : '—'}
                    </td>
                    <td className="py-2 pr-3 text-slate-600">{t(`discrete.${r.fasting_status}`, { defaultValue: r.fasting_status })}</td>
                    <td className="py-2 pr-3 text-slate-600">{r.laboratory_name || '—'}</td>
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
