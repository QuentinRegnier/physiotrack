import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { apiRequest } from '../services/api';
import { LongitudinalChart } from '../components/charts/LongitudinalChart';
import { formatClinicalLabel, formatDate, formatNumber } from '../i18n';

type Granularity = 'daily' | 'weekly' | 'monthly' | 'quarterly' | 'yearly';

interface SeriesBundle {
  raw: Array<{ date: string; value: number }>;
  aggregated: Array<{ date: string; mean: number; smoothed?: number | null }>;
}

interface Annotation {
  date: string;
  title: string;
  event_type: string;
}

export const ProgressPage: React.FC = () => {
  const { t } = useTranslation();
  const [granularity, setGranularity] = useState<Granularity>('weekly');
  const [showRaw, setShowRaw] = useState(true);
  const [showSmooth, setShowSmooth] = useState(true);

  const smoothParam = showSmooth ? '&smoothing=3' : '';

  const weightQ = useQuery({
    queryKey: ['progress-weight', granularity, showSmooth],
    queryFn: () =>
      apiRequest<{
        weight: SeriesBundle;
        waist_circumference: SeriesBundle;
        annotations: Annotation[];
      }>(`/progress/weight?granularity=${granularity}${smoothParam}`),
  });

  const bcQ = useQuery({
    queryKey: ['progress-bc', granularity, showSmooth],
    queryFn: () =>
      apiRequest<{
        series: Record<string, SeriesBundle>;
        annotations: Annotation[];
      }>(`/progress/body-composition?granularity=${granularity}${smoothParam}`),
  });

  const metaQ = useQuery({
    queryKey: ['progress-meta', granularity],
    queryFn: () =>
      apiRequest<{
        series: Record<string, SeriesBundle>;
        annotations: Annotation[];
      }>(`/progress/metabolic?granularity=${granularity}`),
  });

  const summaryQ = useQuery({
    queryKey: ['progress-summary'],
    queryFn: () =>
      apiRequest<{
        total_measurements: number;
        total_labs: number;
        comparisons: Array<{
          domain: string;
          metric: string;
          from_date: string | null;
          from_value: number | null;
          to_date: string | null;
          to_value: number | null;
          unit: string | null;
          delta: number | null;
        }>;
      }>('/progress/summary'),
  });

  const pickPoints = (bundle?: SeriesBundle) => {
    if (!bundle) return [];
    return showRaw && granularity === 'daily' ? bundle.raw : bundle.aggregated;
  };

  const annotations = weightQ.data?.annotations || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{t('progress.title')}</h1>
        <p className="mt-1 text-sm text-slate-600">{t('progress.subtitle')}</p>
      </div>

      {/* Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="mr-1 text-xs font-semibold text-slate-500">{t('progress.granularity')}:</span>
          {(['daily', 'weekly', 'monthly', 'quarterly', 'yearly'] as Granularity[]).map((g) => (
            <button
              key={g}
              type="button"
              onClick={() => setGranularity(g)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                granularity === g
                  ? 'bg-navy-900 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {t(`progress.${g}`)}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-4 text-xs text-slate-700">
          <label className="inline-flex items-center gap-1.5 cursor-pointer">
            <input type="checkbox" checked={showRaw} onChange={(e) => setShowRaw(e.target.checked)} />
            {t('progress.showRaw')}
          </label>
          <label className="inline-flex items-center gap-1.5 cursor-pointer">
            <input type="checkbox" checked={showSmooth} onChange={(e) => setShowSmooth(e.target.checked)} />
            {t('progress.showSmooth')}
          </label>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <LongitudinalChart
          title={t('measurements.types.weight')}
          unit="kg"
          data={pickPoints(weightQ.data?.weight)}
          showSmoothed={showSmooth}
          annotations={annotations}
          color="#0B1F3A"
        />
        <LongitudinalChart
          title={t('measurements.types.waist_circumference')}
          unit="cm"
          data={pickPoints(weightQ.data?.waist_circumference)}
          showSmoothed={showSmooth}
          annotations={annotations}
          color="#0D9488"
        />
        <LongitudinalChart
          title={t('bodyComp.fatMass')}
          unit="kg"
          data={pickPoints(bcQ.data?.series?.fat_mass_kg)}
          showSmoothed={showSmooth}
          annotations={annotations}
          color="#D97706"
        />
        <LongitudinalChart
          title={t('bodyComp.fatFreeMass')}
          unit="kg"
          data={pickPoints(bcQ.data?.series?.fat_free_mass_kg)}
          showSmoothed={showSmooth}
          annotations={annotations}
          color="#059669"
        />
        {Object.entries(metaQ.data?.series || {}).map(([marker, bundle]) => (
          <LongitudinalChart
            key={marker}
            title={formatClinicalLabel(marker)}
            data={pickPoints(bundle)}
            showSmoothed={false}
            annotations={annotations}
            color="#2563EB"
          />
        ))}
      </div>

      {/* Date-to-Date Comparison Table */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <h2 className="text-sm font-bold text-slate-900 mb-3">{t('progress.compareTitle')}</h2>
        {!summaryQ.data?.comparisons?.length ? (
          <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 text-slate-500">
                <tr>
                  <th className="py-2 pr-3">{t('progress.metric')}</th>
                  <th className="py-2 pr-3">{t('progress.earliest')}</th>
                  <th className="py-2 pr-3">{t('progress.latest')}</th>
                  <th className="py-2">{t('progress.delta')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {summaryQ.data.comparisons.map((c) => (
                  <tr key={`${c.domain}-${c.metric}`}>
                    <td className="py-2 pr-3 font-semibold text-slate-900">{formatClinicalLabel(c.metric)}</td>
                    <td className="py-2 pr-3 text-slate-600">
                      {c.from_value !== null ? `${formatNumber(c.from_value, 2)} ${c.unit || ''}` : '—'}{' '}
                      <span className="text-slate-400">({c.from_date ? formatDate(c.from_date) : '—'})</span>
                    </td>
                    <td className="py-2 pr-3 font-semibold text-navy-900">
                      {c.to_value !== null ? `${formatNumber(c.to_value, 2)} ${c.unit || ''}` : '—'}{' '}
                      <span className="font-normal text-slate-400">({c.to_date ? formatDate(c.to_date) : '—'})</span>
                    </td>
                    <td className="py-2 font-bold text-teal-700">
                      {c.delta !== null ? `${c.delta > 0 ? '+' : ''}${formatNumber(c.delta, 2)} ${c.unit || ''}` : '—'}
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
