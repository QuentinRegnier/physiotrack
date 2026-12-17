import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { RefreshCw } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { IndicatorSnapshotItem, UniversalStatus, ConfidenceLevel, ReferenceBand } from '../types/api';
import { MetricCard } from '../components/MetricCard';
import { IndicatorDetailModal } from '../components/IndicatorDetailModal';
import { formatClinicalLabel } from '../i18n';

interface RawIndicatorResult {
  indicator_id: string;
  metadata: {
    name: string;
    name_fr: string;
    category: string;
    formula: string;
    scientific_reference: string;
    reference_id: string | null;
    limitations: string;
    limitations_fr: string;
  };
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
  inputs_used: Record<string, unknown>;
  missing_inputs: string[];
  warnings: string[];
  explanation_en: string;
  explanation_fr: string;
  observation_date: string | null;
}

function toSnapshotItem(r: RawIndicatorResult): IndicatorSnapshotItem {
  return {
    indicator_id: r.indicator_id,
    name: r.metadata.name,
    name_fr: r.metadata.name_fr,
    category: r.metadata.category,
    value: r.value,
    unit: r.unit,
    calculable: r.calculable,
    status: r.status,
    status_label_en: r.status_label_en,
    status_label_fr: r.status_label_fr,
    has_validated_threshold: r.has_validated_threshold,
    reference_category: r.reference_category,
    reference_bands: r.reference_bands || [],
    confidence: r.confidence,
    formula: r.metadata.formula,
    inputs_used: r.inputs_used,
    missing_inputs: r.missing_inputs,
    warnings: r.warnings,
    explanation_en: r.explanation_en,
    explanation_fr: r.explanation_fr,
    scientific_reference: r.metadata.scientific_reference,
    reference_id: r.metadata.reference_id,
    limitations: r.metadata.limitations,
    limitations_fr: r.metadata.limitations_fr,
    observation_date: r.observation_date,
  };
}

export const IndicatorsPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const [selectedCat, setSelectedCat] = useState<string>('all');
  const [selectedInd, setSelectedInd] = useState<IndicatorSnapshotItem | null>(null);

  const indicatorsQ = useQuery({
    queryKey: ['indicators-results'],
    queryFn: () =>
      apiRequest<{ count: number; calculable_count: number; results: RawIndicatorResult[] }>(
        '/indicators/results'
      ),
  });

  const allItems = (indicatorsQ.data?.results || []).map(toSnapshotItem);
  const categories = Array.from(new Set(allItems.map((i) => i.category)));
  const filtered = selectedCat === 'all' ? allItems : allItems.filter((i) => i.category === selectedCat);
  const calculable = filtered.filter((i) => i.calculable);
  const unavailable = filtered.filter((i) => !i.calculable);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">{t('indicators.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('indicators.subtitle')}</p>
        </div>
        <button
          type="button"
          onClick={() => indicatorsQ.refetch()}
          className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800"
        >
          <RefreshCw className={`h-4 w-4 ${indicatorsQ.isFetching ? 'animate-spin' : ''}`} />
          {t('indicators.recalculate')}
        </button>
      </div>

      {/* Category Filter */}
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => setSelectedCat('all')}
          className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
            selectedCat === 'all' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          {t('overview.viewAll')} ({allItems.length})
        </button>
        {categories.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => setSelectedCat(cat)}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
              selectedCat === cat ? 'bg-teal-700 text-white' : 'bg-white border border-slate-200 text-slate-700'
            }`}
          >
            {t(`indicators.categories.${cat}`, { defaultValue: cat.replace(/_/g, ' ') })}
          </button>
        ))}
      </div>

      {/* Calculable Indicators */}
      <section className="space-y-3">
        <h2 className="text-sm font-bold uppercase tracking-wide text-slate-600">
          {t('indicators.calculable')} ({calculable.length})
        </h2>
        {calculable.length === 0 ? (
          <p className="rounded-xl border border-slate-200 bg-white p-4 text-xs text-slate-500">
            {t('common.noRecords')}
          </p>
        ) : (
          <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
            {calculable.map((ind) => (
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
        )}
      </section>

      {/* Unavailable Indicators */}
      {unavailable.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-sm font-bold uppercase tracking-wide text-slate-500">
            {t('indicators.unavailable')} ({unavailable.length})
          </h2>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {unavailable.map((ind) => (
              <button
                key={ind.indicator_id}
                type="button"
                onClick={() => setSelectedInd(ind)}
                className="rounded-xl border border-dashed border-slate-300 bg-slate-50/70 p-4 text-left hover:border-teal-500 transition-colors"
              >
                <div className="text-xs font-bold text-slate-800">{isFr ? ind.name_fr : ind.name}</div>
                <p className="mt-1 text-[11px] text-slate-500">
                  {t('indicators.missingInputs')}: {ind.missing_inputs.map((m) => formatClinicalLabel(m)).join(', ') || '—'}
                </p>
              </button>
            ))}
          </div>
        </section>
      )}

      <IndicatorDetailModal indicator={selectedInd} onClose={() => setSelectedInd(null)} />
    </div>
  );
};
