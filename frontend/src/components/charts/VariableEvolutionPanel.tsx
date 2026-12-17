import React, { useMemo } from 'react';
import { useTranslation } from 'react-i18next';
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ArrowDownRight, ArrowRight, ArrowUpRight, Clock, TrendingUp } from 'lucide-react';
import { formatDate, formatNumber } from '../../i18n';

export interface EvolutionPoint {
  date: string;
  value: number;
  unit?: string;
  refLower?: number | null;
  refUpper?: number | null;
  context?: string | null;
}

interface VariableEvolutionPanelProps {
  title: string;
  unit?: string;
  points: EvolutionPoint[];
  color?: string;
}

export function formatElapsedDuration(
  fromIso: string,
  toIso: string,
  isFr: boolean,
  prefixPlus = true
): string {
  const ms = new Date(toIso).getTime() - new Date(fromIso).getTime();
  const days = Math.round(ms / 86400000);
  const plus = prefixPlus && days > 0 ? '+' : '';

  if (days <= 0) {
    const hours = Math.round(ms / 3600000);
    if (hours <= 0) return isFr ? 'même jour' : 'same day';
    return `${prefixPlus ? '+' : ''}${hours} h`;
  }
  if (days < 30) {
    if (isFr) return days === 1 ? `${plus}1 jour` : `${plus}${days} j`;
    return days === 1 ? `${plus}1 day` : `${plus}${days} d`;
  }
  if (days < 365) {
    const months = Math.round(days / 30.4375);
    if (months >= 12) return isFr ? `${plus}1 an` : `${plus}1 yr`;
    const remDiff = days - Math.round(months * 30.4375);
    if (Math.abs(remDiff) <= 4) {
      return isFr ? `${plus}${months} mois` : `${plus}${months} mo`;
    }
    const wholeMonths = Math.floor(days / 30.4375);
    const rem = Math.round(days - wholeMonths * 30.4375);
    if (rem <= 2 || wholeMonths === 0) {
      const m = Math.max(1, wholeMonths);
      return isFr ? `${plus}${m} mois` : `${plus}${m} mo`;
    }
    return isFr ? `${plus}${wholeMonths} mois ${rem} j` : `${plus}${wholeMonths} mo ${rem} d`;
  }
  let years = Math.floor(days / 365.25);
  let remMonths = Math.round((days - years * 365.25) / 30.4375);
  if (remMonths >= 12) {
    years += 1;
    remMonths = 0;
  }
  if (isFr) {
    const yStr = years === 1 ? '1 an' : `${years} ans`;
    return remMonths > 0 ? `${plus}${yStr} ${remMonths} mois` : `${plus}${yStr}`;
  }
  const yStr = years === 1 ? '1 yr' : `${years} yrs`;
  return remMonths > 0 ? `${plus}${yStr} ${remMonths} mo` : `${plus}${yStr}`;
}

export const VariableEvolutionPanel: React.FC<VariableEvolutionPanelProps> = ({
  title,
  unit = '',
  points,
  color = '#0D9488',
}) => {
  const { i18n } = useTranslation();
  const isFr = i18n.language === 'fr';

  const ordered = useMemo(
    () =>
      [...points]
        .filter((p) => Number.isFinite(p.value))
        .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime()),
    [points]
  );

  const effectiveUnit = unit || ordered[ordered.length - 1]?.unit || '';
  const refLower = useMemo(
    () => [...ordered].reverse().find((p) => p.refLower !== null && p.refLower !== undefined)?.refLower ?? null,
    [ordered]
  );
  const refUpper = useMemo(
    () => [...ordered].reverse().find((p) => p.refUpper !== null && p.refUpper !== undefined)?.refUpper ?? null,
    [ordered]
  );

  const chartData = useMemo(() => {
    return ordered.map((p, idx) => {
      const prev = idx > 0 ? ordered[idx - 1] : null;
      const delta = prev ? p.value - prev.value : null;
      const pct = prev && prev.value !== 0 ? ((p.value - prev.value) / Math.abs(prev.value)) * 100 : null;
      const elapsed = prev ? formatElapsedDuration(prev.date, p.date, isFr, true) : null;
      return {
        ts: new Date(p.date).getTime(),
        date: p.date,
        label: formatDate(p.date),
        value: p.value,
        delta,
        pct,
        elapsed,
        context: p.context || null,
      };
    });
  }, [ordered, isFr]);

  if (ordered.length === 0) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <TrendingUp className="h-4 w-4 text-teal-600" />
          {title}
        </div>
        <p className="mt-4 text-center text-xs text-slate-500">
          {isFr ? 'Aucune observation enregistrée pour ce paramètre.' : 'No observations recorded for this parameter yet.'}
        </p>
      </div>
    );
  }

  const first = ordered[0];
  const latest = ordered[ordered.length - 1];
  const overallDelta = ordered.length >= 2 ? latest.value - first.value : null;
  const overallPct =
    overallDelta !== null && first.value !== 0 ? (overallDelta / Math.abs(first.value)) * 100 : null;
  const totalSpan =
    ordered.length >= 2 ? formatElapsedDuration(first.date, latest.date, isFr, false) : null;

  const vals = ordered.map((p) => p.value);
  const minVal = Math.min(...vals);
  const maxVal = Math.max(...vals);

  const yCandidates = [...vals];
  if (refLower !== null) yCandidates.push(refLower);
  if (refUpper !== null) yCandidates.push(refUpper);
  const yLo = Math.min(...yCandidates);
  const yHi = Math.max(...yCandidates);
  const yPad = Math.max((yHi - yLo) * 0.14, Math.abs(yLo) * 0.08, 0.5);
  const yDomain: [number, number] = [
    yLo >= 0 ? Math.max(0, Number((yLo - yPad).toFixed(3))) : Number((yLo - yPad).toFixed(3)),
    Number((yHi + yPad).toFixed(3)),
  ];

  const distinctTimestamps = new Set(chartData.map((d) => d.ts)).size;
  const useTimeScale = distinctTimestamps >= 2;

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="flex items-center gap-2 text-base font-bold text-navy-900">
            <TrendingUp className="h-4 w-4 text-teal-600" />
            {title}
            {effectiveUnit && (
              <span className="text-xs font-medium text-slate-500">({effectiveUnit})</span>
            )}
          </h2>
          <p className="text-xs text-slate-500">
            {ordered.length}{' '}
            {ordered.length > 1
              ? isFr
                ? 'mesures enregistrées'
                : 'recorded measurements'
              : isFr
                ? 'mesure enregistrée'
                : 'recorded measurement'}
            {totalSpan ? ` · ${isFr ? 'Suivi sur' : 'Tracked over'} ${totalSpan}` : ''}
          </p>
        </div>

        {(refLower !== null || refUpper !== null) && (
          <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-medium text-emerald-800">
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            {isFr ? 'Réf. labo' : 'Lab ref'}:{' '}
            {refLower !== null ? formatNumber(refLower, 2) : '—'} –{' '}
            {refUpper !== null ? formatNumber(refUpper, 2) : '—'} {effectiveUnit}
          </span>
        )}
      </div>

      {/* KPI Strip */}
      <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
        <div className="rounded-lg border border-slate-200 bg-slate-50/70 p-3">
          <div className="text-[11px] text-slate-500">{isFr ? 'Dernière valeur' : 'Latest value'}</div>
          <div className="mt-0.5 text-lg font-bold text-navy-900 tabular-nums">
            {formatNumber(latest.value, 2)} <span className="text-xs font-normal text-slate-500">{effectiveUnit}</span>
          </div>
          <div className="text-[10px] text-slate-400">{formatDate(latest.date)}</div>
        </div>

        <div className="rounded-lg border border-slate-200 bg-slate-50/70 p-3">
          <div className="text-[11px] text-slate-500">
            {isFr ? 'Évolution globale' : 'Overall change'}
          </div>
          <div className="mt-0.5 text-lg font-bold text-teal-700 tabular-nums">
            {overallDelta !== null ? (
              <>
                {overallDelta > 0 ? '+' : ''}
                {formatNumber(overallDelta, 2)}{' '}
                <span className="text-xs font-normal">{effectiveUnit}</span>
              </>
            ) : (
              '—'
            )}
          </div>
          <div className="text-[10px] text-slate-500">
            {overallPct !== null
              ? `${overallPct > 0 ? '+' : ''}${formatNumber(overallPct, 1)} %${totalSpan ? ` (${totalSpan})` : ''}`
              : isFr
                ? '1 seule mesure'
                : 'Single point'}
          </div>
        </div>

        <div className="rounded-lg border border-slate-200 bg-slate-50/70 p-3">
          <div className="text-[11px] text-slate-500">{isFr ? 'Min / Max' : 'Min / Max'}</div>
          <div className="mt-0.5 text-sm font-bold text-slate-900 tabular-nums">
            {formatNumber(minVal, 2)} – {formatNumber(maxVal, 2)}
          </div>
          <div className="text-[10px] text-slate-400">{effectiveUnit || '—'}</div>
        </div>

        <div className="rounded-lg border border-slate-200 bg-slate-50/70 p-3">
          <div className="text-[11px] text-slate-500">{isFr ? 'Première mesure' : 'Baseline'}</div>
          <div className="mt-0.5 text-sm font-bold text-slate-900 tabular-nums">
            {formatNumber(first.value, 2)} {effectiveUnit}
          </div>
          <div className="text-[10px] text-slate-400">{formatDate(first.date)}</div>
        </div>
      </div>

      {/* Time-Proportional Line Chart */}
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData} margin={{ top: 12, right: 20, left: -6, bottom: 6 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
            {useTimeScale ? (
              <XAxis
                dataKey="ts"
                type="number"
                scale="time"
                domain={['dataMin', 'dataMax']}
                tickFormatter={(v: number) => formatDate(new Date(v).toISOString())}
                tick={{ fontSize: 11, fill: '#64748B' }}
              />
            ) : (
              <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#64748B' }} />
            )}
            <YAxis domain={yDomain} tick={{ fontSize: 11, fill: '#64748B' }} />
            {refLower !== null && refUpper !== null && refUpper > refLower && (
              <ReferenceArea
                y1={refLower}
                y2={refUpper}
                fill="#10B981"
                fillOpacity={0.12}
                strokeOpacity={0}
              />
            )}
            {refLower !== null && (
              <ReferenceLine y={refLower} stroke="#10B981" strokeDasharray="4 4" strokeOpacity={0.7} />
            )}
            {refUpper !== null && (
              <ReferenceLine y={refUpper} stroke="#10B981" strokeDasharray="4 4" strokeOpacity={0.7} />
            )}
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload || !payload.length) return null;
                const d = payload[0].payload as (typeof chartData)[number];
                return (
                  <div className="rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-xs shadow-lg space-y-1">
                    <div className="font-bold text-navy-900">{formatDate(d.date, true)}</div>
                    <div className="text-sm font-bold text-teal-700 tabular-nums">
                      {formatNumber(d.value, 3)} {effectiveUnit}
                    </div>
                    {d.delta !== null && d.elapsed && (
                      <div className="text-[11px] text-slate-600">
                        {d.elapsed} :{' '}
                        <span className="font-semibold">
                          {d.delta > 0 ? '+' : ''}
                          {formatNumber(d.delta, 2)} {effectiveUnit}
                          {d.pct !== null
                            ? ` (${d.pct > 0 ? '+' : ''}${formatNumber(d.pct, 1)} %)`
                            : ''}
                        </span>
                      </div>
                    )}
                    {d.context && <div className="text-[10px] text-slate-400">{d.context}</div>}
                  </div>
                );
              }}
            />
            <Line
              type="monotone"
              dataKey="value"
              name={effectiveUnit ? `${title} (${effectiveUnit})` : title}
              stroke={color}
              strokeWidth={2.4}
              dot={{ r: 4.5, fill: '#0F2342', stroke: '#ffffff', strokeWidth: 1.5 }}
              activeDot={{ r: 6.5, fill: color }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Step-by-step Chronological Trajectory */}
      {chartData.length >= 2 && (
        <div className="rounded-xl border border-slate-100 bg-slate-50/70 p-3.5 space-y-2">
          <div className="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wide text-slate-600">
            <Clock className="h-3.5 w-3.5 text-teal-600" />
            {isFr ? 'Évolution chronologique étape par étape' : 'Step-by-step chronological progression'}
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {chartData.slice(-8).map((step, idx) => (
              <React.Fragment key={`${step.date}-${idx}`}>
                {idx > 0 && step.elapsed && (
                  <div className="flex flex-col items-center px-1 text-[10px] text-slate-500">
                    <span className="font-semibold text-teal-700">{step.elapsed}</span>
                    <ArrowRight className="h-3 w-3 text-slate-400" />
                  </div>
                )}
                <div className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs shadow-2xs">
                  <div className="flex items-center gap-1 font-bold text-navy-900 tabular-nums">
                    {formatNumber(step.value, 2)} {effectiveUnit}
                    {step.delta !== null && step.delta !== 0 && (
                      step.delta > 0 ? (
                        <ArrowUpRight className="h-3.5 w-3.5 text-sky-600" />
                      ) : (
                        <ArrowDownRight className="h-3.5 w-3.5 text-teal-600" />
                      )
                    )}
                  </div>
                  <div className="text-[10px] text-slate-500">
                    {step.label}
                    {step.delta !== null && (
                      <span className="ml-1 font-medium text-slate-600">
                        ({step.delta > 0 ? '+' : ''}
                        {formatNumber(step.delta, 2)}
                        {step.pct !== null
                          ? ` / ${step.pct > 0 ? '+' : ''}${formatNumber(step.pct, 1)} %`
                          : ''}
                        )
                      </span>
                    )}
                  </div>
                </div>
              </React.Fragment>
            ))}
          </div>
        </div>
      )}
    </section>
  );
};
