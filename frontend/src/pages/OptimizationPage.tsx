import React from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { AlertTriangle, Info, RefreshCw, Target } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { OptimizationRecord } from '../types/api';
import { ConfidenceBadge } from '../components/StatusBadge';
import { ParetoChart } from '../components/charts/ParetoChart';
import { formatDate, formatNumber } from '../i18n';

export const OptimizationPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();

  const optQ = useQuery({
    queryKey: ['optimization-latest'],
    queryFn: () => apiRequest<OptimizationRecord>('/optimization/latest'),
  });

  const runMut = useMutation({
    mutationFn: () => apiRequest<OptimizationRecord>('/optimization/run', { method: 'POST' }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['optimization-latest'] }),
  });

  const opt = optQ.data;
  const targets = opt?.body_composition_targets as Record<string, unknown> | null;
  const forbes = opt?.forbes_projection as Record<string, unknown> | null;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">{t('optimization.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('optimization.subtitle')}</p>
        </div>
        <button
          type="button"
          disabled={runMut.isPending}
          onClick={() => runMut.mutate()}
          className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${runMut.isPending ? 'animate-spin' : ''}`} />
          {t('optimization.runNow')}
        </button>
      </div>

      {opt && (
        <>
          {/* Summary Banner */}
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Target className="h-5 w-5 text-teal-600" />
                <span className="text-sm font-bold text-navy-900 uppercase">{opt.status.replace('_', ' ')}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-400">{formatDate(opt.computed_at, true)}</span>
                <ConfidenceBadge level={opt.confidence_level} />
              </div>
            </div>
            <p className="text-sm text-slate-700 leading-relaxed">
              {isFr ? opt.summary_message_fr : opt.summary_message_en}
            </p>
          </div>

          {/* Target Range Cards */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <div className="text-xs font-semibold uppercase text-slate-500">{t('optimization.weightInterval')}</div>
              <div className="mt-2 text-2xl font-bold text-navy-900">
                {opt.weight_range
                  ? `${formatNumber(opt.weight_range.target_min_kg, 1)} – ${formatNumber(opt.weight_range.target_max_kg, 1)} kg`
                  : '—'}
              </div>
              {opt.weight_range && (
                <p className="mt-1 text-[11px] text-slate-500">
                  ±{formatNumber(opt.weight_range.uncertainty_margin_kg, 1)} kg · {opt.weight_range.derived_from}
                </p>
              )}
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <div className="text-xs font-semibold uppercase text-slate-500">{t('optimization.fatMassInterval')}</div>
              <div className="mt-2 text-2xl font-bold text-teal-700">
                {targets?.fat_mass_kg
                  ? `${formatNumber((targets.fat_mass_kg as { min: number; max: number }).min, 1)} – ${formatNumber((targets.fat_mass_kg as { min: number; max: number }).max, 1)} kg`
                  : '—'}
              </div>
              {Boolean(targets?.body_fat_pct) && (
                <p className="mt-1 text-[11px] text-slate-500">
                  BF%: {formatNumber((targets!.body_fat_pct as { min: number; max: number }).min, 1)} –{' '}
                  {formatNumber((targets!.body_fat_pct as { min: number; max: number }).max, 1)}%
                </p>
              )}
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <div className="text-xs font-semibold uppercase text-slate-500">{t('optimization.ffmInterval')}</div>
              <div className="mt-2 text-2xl font-bold text-emerald-700">
                {targets?.fat_free_mass_kg
                  ? `≥ ${formatNumber((targets.fat_free_mass_kg as { min: number }).min, 1)} kg`
                  : '—'}
              </div>
              <p className="mt-1 text-[11px] text-slate-500">Lean / FFM preservation constraint</p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <div className="text-xs font-semibold uppercase text-slate-500">{t('optimization.waistInterval')}</div>
              <div className="mt-2 text-2xl font-bold text-slate-900">
                {targets?.waist_cm
                  ? `< ${formatNumber((targets.waist_cm as { max: number }).max, 1)} cm`
                  : '—'}
              </div>
              <p className="mt-1 text-[11px] text-slate-500">WHtR &lt; 0.50 reference boundary</p>
            </div>
          </div>

          {/* Pareto Frontier */}
          {opt.pareto_frontier?.length > 0 && (
            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
              <h2 className="text-sm font-bold text-slate-900">{t('optimization.paretoTitle')}</h2>
              <ParetoChart points={opt.pareto_frontier} />
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-slate-200 text-slate-500">
                    <tr>
                      <th className="py-2 pr-3">Weight (kg)</th>
                      <th className="py-2 pr-3">Fat Mass (kg)</th>
                      <th className="py-2 pr-3">FFM (kg)</th>
                      <th className="py-2 pr-3">BF (%)</th>
                      <th className="py-2 pr-3">FMI / FFMI</th>
                      <th className="py-2">Trade-off</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {opt.pareto_frontier.map((p, idx) => (
                      <tr key={idx}>
                        <td className="py-2 pr-3 font-bold text-navy-900">{p.target_weight_kg}</td>
                        <td className="py-2 pr-3">{p.target_fat_mass_kg} ({p.delta_fat_mass_kg > 0 ? '+' : ''}{p.delta_fat_mass_kg})</td>
                        <td className="py-2 pr-3">{p.target_ffm_kg} ({p.delta_ffm_kg > 0 ? '+' : ''}{p.delta_ffm_kg})</td>
                        <td className="py-2 pr-3">{p.target_body_fat_pct}%</td>
                        <td className="py-2 pr-3">{p.target_fmi} / {p.target_ffmi}</td>
                        <td className="py-2 text-slate-600">{isFr ? p.tradeoff_note_fr : p.tradeoff_note_en}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}

          {/* Forbes (1987) Companion Curve & State Vector X */}
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
            {forbes && (
              <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-2.5 text-xs">
                <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
                  <Info className="h-4 w-4 text-teal-600" />
                  {t('optimization.forbesTitle')}
                </h2>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(forbes)
                    .filter(([, v]) => typeof v !== 'object')
                    .map(([k, v]) => (
                      <div key={k} className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                        <div className="text-[10px] uppercase text-slate-500">{k.replace(/_/g, ' ')}</div>
                        <div className="font-semibold text-slate-900">{String(v)}</div>
                      </div>
                    ))}
                </div>
                {Array.isArray(forbes.caveats) && (
                  <ul className="list-disc pl-4 space-y-1 text-slate-600">
                    {(forbes.caveats as string[]).map((c, idx) => (
                      <li key={idx}>{c}</li>
                    ))}
                  </ul>
                )}
              </section>
            )}

            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-2.5 text-xs">
              <h2 className="text-sm font-bold text-slate-900">{t('optimization.stateVectorTitle')}</h2>
              <div className="grid grid-cols-2 gap-2">
                {Object.entries(opt.current_state_vector || {}).map(([k, v]) => (
                  <div key={k} className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                    <div className="text-[10px] uppercase text-slate-500">{k.replace(/_/g, ' ')}</div>
                    <div className="font-semibold text-slate-900">
                      {v === null || v === undefined ? '—' : String(v)}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </div>

          {/* Uncertainty, Missing Inputs & Limitations */}
          <section className="rounded-xl border border-amber-200 bg-amber-50/60 p-5 space-y-2.5 text-xs text-amber-950">
            <h2 className="flex items-center gap-2 text-sm font-bold">
              <AlertTriangle className="h-4 w-4 text-amber-700" />
              {t('optimization.uncertaintyTitle')}
            </h2>
            {opt.missing_inputs?.length > 0 && (
              <p>
                <strong>{t('indicators.missingInputs')}:</strong> {opt.missing_inputs.join(', ')}
              </p>
            )}
            <ul className="list-disc pl-5 space-y-1">
              {(opt.limitations || []).map((lim, idx) => (
                <li key={idx}>{lim}</li>
              ))}
            </ul>
          </section>
        </>
      )}
    </div>
  );
};
