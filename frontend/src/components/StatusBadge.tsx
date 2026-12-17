import React from 'react';
import { useTranslation } from 'react-i18next';
import {
  AlertOctagon,
  AlertTriangle,
  CheckCircle2,
  Eye,
  HelpCircle,
  ShieldAlert,
} from 'lucide-react';

interface StatusBadgeProps {
  status: string;
  size?: 'sm' | 'md';
}

const STYLE_MAP: Record<string, { classes: string; Icon: React.FC<{ className?: string }> }> = {
  FAVORABLE: {
    classes: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    Icon: CheckCircle2,
  },
  NORMAL: {
    classes: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    Icon: CheckCircle2,
  },
  RESOLVED: {
    classes: 'bg-teal-50 text-teal-800 border-teal-200',
    Icon: CheckCircle2,
  },
  WATCH: {
    classes: 'bg-amber-50 text-amber-800 border-amber-200',
    Icon: Eye,
  },
  ABNORMAL: {
    classes: 'bg-orange-50 text-orange-800 border-orange-200',
    Icon: AlertTriangle,
  },
  CONCERNING: {
    classes: 'bg-red-50 text-red-800 border-red-200',
    Icon: ShieldAlert,
  },
  URGENT: {
    classes: 'bg-red-700 text-white border-red-800',
    Icon: AlertOctagon,
  },
  CRITICAL: {
    classes: 'bg-red-700 text-white border-red-800',
    Icon: AlertOctagon,
  },
  UNKNOWN: {
    classes: 'bg-slate-100 text-slate-600 border-slate-200',
    Icon: HelpCircle,
  },
};

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, size = 'sm' }) => {
  const { t } = useTranslation();
  const cfg = STYLE_MAP[status] || STYLE_MAP.UNKNOWN;
  const Icon = cfg.Icon;
  const pad = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-2.5 py-1 text-xs';

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border font-medium whitespace-nowrap ${pad} ${cfg.classes}`}
    >
      <Icon className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
      <span>{t(`status.${status}`, { defaultValue: status })}</span>
    </span>
  );
};

export const ConfidenceBadge: React.FC<{ level: string }> = ({ level }) => {
  const { t } = useTranslation();
  const cls =
    level === 'HIGH_CONFIDENCE'
      ? 'bg-sky-50 text-sky-800 border-sky-200'
      : level === 'MODERATE_CONFIDENCE'
        ? 'bg-indigo-50 text-indigo-800 border-indigo-200'
        : level === 'LOW_CONFIDENCE'
          ? 'bg-amber-50 text-amber-800 border-amber-200'
          : 'bg-slate-100 text-slate-600 border-slate-200';
  return (
    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-[11px] font-medium ${cls}`}>
      {t(`status.${level}`, { defaultValue: level })}
    </span>
  );
};
