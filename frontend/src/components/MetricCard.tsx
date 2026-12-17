import React from 'react';
import { useTranslation } from 'react-i18next';
import { ArrowDownRight, ArrowRight, ArrowUpRight, Info } from 'lucide-react';
import { formatDate, formatNumber } from '../i18n';
import { ConfidenceBadge, StatusBadge } from './StatusBadge';

export interface MetricCardProps {
  title: string;
  value: number | string | null;
  unit?: string;
  date?: string | null;
  previousValue?: number | null;
  status?: string;
  referenceRange?: string | null;
  confidence?: string;
  qualityNote?: string;
  onClick?: () => void;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  unit,
  date,
  previousValue,
  status = 'UNKNOWN',
  referenceRange,
  confidence,
  qualityNote,
  onClick,
}) => {
  const { t } = useTranslation();
  const numVal = typeof value === 'number' ? value : null;
  const delta = numVal !== null && previousValue !== null && previousValue !== undefined
    ? numVal - previousValue
    : null;

  return (
    <button
      type="button"
      onClick={onClick}
      className="group w-full text-left rounded-xl border border-slate-200/90 bg-white p-4 shadow-xs transition-all hover:border-teal-500/50 hover:shadow-md focus:outline-none focus:ring-2 focus:ring-teal-500/40"
    >
      <div className="flex items-start justify-between gap-2">
        <span className="text-xs font-semibold uppercase tracking-wide text-slate-500 line-clamp-1">
          {title}
        </span>
        <StatusBadge status={status} />
      </div>

      <div className="mt-3 flex items-baseline gap-1.5">
        <span className="text-2xl font-bold tracking-tight text-slate-900">
          {value === null || value === undefined
            ? '—'
            : typeof value === 'number'
              ? formatNumber(value, 2)
              : value}
        </span>
        {unit && value !== null && value !== undefined && (
          <span className="text-xs font-medium text-slate-500">{unit}</span>
        )}
      </div>

      <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-500">
        <span>{date ? formatDate(date) : t('overview.noDataYet')}</span>
        {delta !== null && (
          <span className="inline-flex items-center gap-0.5 font-medium text-slate-700">
            {delta > 0.001 ? (
              <ArrowUpRight className="h-3.5 w-3.5 text-slate-500" />
            ) : delta < -0.001 ? (
              <ArrowDownRight className="h-3.5 w-3.5 text-slate-500" />
            ) : (
              <ArrowRight className="h-3.5 w-3.5 text-slate-400" />
            )}
            {delta > 0 ? '+' : ''}
            {formatNumber(delta, 2)} ({t('overview.previous')}: {formatNumber(previousValue, 2)})
          </span>
        )}
      </div>

      {referenceRange && (
        <p className="mt-2 truncate text-[11px] text-slate-600" title={referenceRange}>
          {referenceRange}
        </p>
      )}

      <div className="mt-3 flex items-center justify-between gap-2 border-t border-slate-100 pt-2">
        {confidence ? <ConfidenceBadge level={confidence} /> : <span className="text-[11px] text-slate-400">{qualityNote || ''}</span>}
        <span className="inline-flex items-center gap-1 text-[11px] font-medium text-teal-700 opacity-80 group-hover:opacity-100">
          <Info className="h-3 w-3" />
        </span>
      </div>
    </button>
  );
};
