import React from 'react';
import type { ReferenceBand, UniversalStatus } from '../types/api';
import { formatNumber } from '../i18n';

interface ReferenceRangeGaugeProps {
  value: number | null;
  unit: string;
  bands: ReferenceBand[];
  isFr: boolean;
}

const BAND_COLORS: Record<UniversalStatus, { bar: string; dot: string; bg: string; text: string; border: string }> = {
  FAVORABLE: {
    bar: 'bg-emerald-500',
    dot: 'bg-emerald-500',
    bg: 'bg-emerald-50',
    text: 'text-emerald-900',
    border: 'border-emerald-300',
  },
  WATCH: {
    bar: 'bg-amber-400',
    dot: 'bg-amber-400',
    bg: 'bg-amber-50',
    text: 'text-amber-900',
    border: 'border-amber-300',
  },
  ABNORMAL: {
    bar: 'bg-orange-500',
    dot: 'bg-orange-500',
    bg: 'bg-orange-50',
    text: 'text-orange-900',
    border: 'border-orange-300',
  },
  CONCERNING: {
    bar: 'bg-rose-600',
    dot: 'bg-rose-600',
    bg: 'bg-rose-50',
    text: 'text-rose-900',
    border: 'border-rose-300',
  },
  URGENT: {
    bar: 'bg-red-700',
    dot: 'bg-red-700',
    bg: 'bg-red-50',
    text: 'text-red-900',
    border: 'border-red-300',
  },
  UNKNOWN: {
    bar: 'bg-slate-400',
    dot: 'bg-slate-400',
    bg: 'bg-slate-50',
    text: 'text-slate-700',
    border: 'border-slate-300',
  },
};

function isValueInBand(val: number, b: ReferenceBand): boolean {
  const loOk = b.lower_bound === null || val >= b.lower_bound;
  const hiOk =
    b.upper_bound === null
      ? true
      : b.upper_inclusive
        ? val <= b.upper_bound
        : val < b.upper_bound;
  return loOk && hiOk;
}

function formatBandBounds(b: ReferenceBand, unit: string): string {
  const u = unit ? ` ${unit}` : '';
  if (b.lower_bound === null && b.upper_bound !== null) {
    return `${b.upper_inclusive ? '≤' : '<'} ${formatNumber(b.upper_bound, 2)}${u}`;
  }
  if (b.lower_bound !== null && b.upper_bound === null) {
    return `≥ ${formatNumber(b.lower_bound, 2)}${u}`;
  }
  if (b.lower_bound !== null && b.upper_bound !== null) {
    return `${formatNumber(b.lower_bound, 2)} – ${formatNumber(b.upper_bound, 2)}${u}`;
  }
  return '—';
}

export const ReferenceRangeGauge: React.FC<ReferenceRangeGaugeProps> = ({
  value,
  unit,
  bands,
  isFr,
}) => {
  if (!bands || bands.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50/70 px-4 py-3 text-xs text-slate-600">
        {isFr
          ? "Cet indicateur issu de la recherche ne dispose pas encore de seuils cliniques universels validés permettant d'afficher une jauge de référence."
          : 'This research indicator does not yet have universally validated clinical cut-offs to render a reference spectrum.'}
      </div>
    );
  }

  // Collect all finite boundaries to build a clean proportional scale
  const finiteBounds: number[] = [];
  for (const b of bands) {
    if (b.lower_bound !== null) finiteBounds.push(b.lower_bound);
    if (b.upper_bound !== null) finiteBounds.push(b.upper_bound);
  }
  const uniqueTicks = Array.from(new Set(finiteBounds)).sort((a, b) => a - b);

  // Determine a sensible outer padding step based on internal band widths or magnitude
  let spanRef: number;
  if (uniqueTicks.length >= 2) {
    spanRef = uniqueTicks[uniqueTicks.length - 1] - uniqueTicks[0];
  } else if (uniqueTicks.length === 1) {
    spanRef = Math.max(Math.abs(uniqueTicks[0]) * 0.3, 1);
  } else {
    spanRef = 10;
  }

  const firstBound = uniqueTicks[0] ?? 0;
  const lastBound = uniqueTicks[uniqueTicks.length - 1] ?? 10;
  const openPad = Math.max(spanRef * 0.45, Math.abs(lastBound - firstBound) * 0.3, Math.abs(firstBound) * 0.12, 0.25);

  let scaleMin = bands[0].lower_bound !== null ? bands[0].lower_bound : firstBound - openPad;
  let scaleMax =
    bands[bands.length - 1].upper_bound !== null
      ? bands[bands.length - 1].upper_bound!
      : lastBound + openPad;

  // Keep domain non-negative when all finite bounds are >= 0 and value >= 0
  if (firstBound >= 0 && (value === null || value >= 0)) {
    scaleMin = Math.max(0, scaleMin);
  }

  // Expand cleanly if the user's current value lies outside the default padding
  if (value !== null) {
    if (value < scaleMin) {
      const extra = (scaleMax - value) * 0.08;
      scaleMin = firstBound >= 0 && value >= 0 ? Math.max(0, value - extra) : value - extra;
    }
    if (value > scaleMax) {
      const extra = (value - scaleMin) * 0.08;
      scaleMax = value + extra;
    }
  }

  const totalSpan = Math.max(scaleMax - scaleMin, 1e-6);
  const toPct = (v: number) => Math.min(100, Math.max(0, ((v - scaleMin) / totalSpan) * 100));

  const segments = bands.map((b) => {
    const start = b.lower_bound === null ? scaleMin : Math.max(scaleMin, b.lower_bound);
    const end = b.upper_bound === null ? scaleMax : Math.min(scaleMax, b.upper_bound);
    const leftPct = toPct(start);
    const widthPct = Math.max(0, toPct(end) - leftPct);
    return { band: b, leftPct, widthPct };
  });

  const valuePct = value !== null ? toPct(value) : null;
  // Clamp pill anchor slightly away from extreme edges so it stays readable inside the card
  const pillLeftPct = valuePct !== null ? Math.min(92, Math.max(8, valuePct)) : null;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 space-y-3">
      <div className="flex items-center justify-between gap-2">
        <h4 className="text-xs font-bold uppercase tracking-wide text-slate-700">
          {isFr ? 'Position par rapport aux seuils de référence' : 'Position vs. Reference Thresholds'}
        </h4>
        {unit && <span className="text-[11px] text-slate-500">{unit}</span>}
      </div>

      {/* Spectrum Gauge + User Arrow */}
      <div className="pt-9 pb-5 relative select-none">
        {/* Pointer badge + downward arrow */}
        {value !== null && valuePct !== null && pillLeftPct !== null && (
          <>
            <div
              className="absolute top-0 -translate-x-1/2 flex flex-col items-center z-20"
              style={{ left: `${pillLeftPct}%` }}
            >
              <span className="whitespace-nowrap rounded-full bg-navy-900 px-3 py-0.5 text-[11px] font-bold text-white shadow-md ring-2 ring-white">
                {isFr ? 'Vous' : 'You'} : {formatNumber(value, 2)}
                {unit ? ` ${unit}` : ''}
              </span>
            </div>
            <div
              className="absolute top-[24px] -translate-x-1/2 z-20 flex flex-col items-center"
              style={{ left: `${valuePct}%` }}
            >
              <div
                className="h-0 w-0 border-l-[7px] border-r-[7px] border-t-[8px] border-l-transparent border-r-transparent border-t-navy-900"
                aria-hidden="true"
              />
              <div className="h-5 w-[3px] bg-navy-900 rounded-full ring-1 ring-white shadow-xs" />
            </div>
          </>
        )}

        {/* Color-coded segmented reference spectrum (green / yellow / orange / red) */}
        <div className="relative h-5 w-full overflow-hidden rounded-full bg-slate-200 ring-1 ring-slate-300/80 shadow-inner">
          {segments.map(({ band, leftPct, widthPct }, idx) => {
            const style = BAND_COLORS[band.status] || BAND_COLORS.UNKNOWN;
            return (
              <div
                key={idx}
                className={`absolute top-0 bottom-0 ${style.bar} transition-all`}
                style={{
                  left: `${leftPct}%`,
                  width: `${widthPct}%`,
                }}
                title={`${formatBandBounds(band, unit)} — ${isFr ? band.label_fr : band.label_en}`}
              />
            );
          })}
          {/* Crisp white dividers at threshold cuts */}
          {uniqueTicks.map((tick) => {
            const pct = toPct(tick);
            if (pct <= 1 || pct >= 99) return null;
            return (
              <div
                key={`div-${tick}`}
                className="absolute top-0 bottom-0 w-[2px] bg-white/95 z-10"
                style={{ left: `${pct}%` }}
              />
            );
          })}
        </div>

        {/* Numeric threshold ticks below the bar */}
        <div className="relative mt-1.5 h-4">
          {uniqueTicks.map((tick) => {
            const pct = toPct(tick);
            return (
              <span
                key={`tick-${tick}`}
                className="absolute -translate-x-1/2 text-[11px] font-semibold text-slate-600 tabular-nums"
                style={{ left: `${Math.min(96, Math.max(4, pct))}%` }}
              >
                {formatNumber(tick, 2)}
              </span>
            );
          })}
        </div>
      </div>

      {/* Band Legend with Active Zone Highlight */}
      <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2">
        {bands.map((b, idx) => {
          const active = value !== null && isValueInBand(value, b);
          const style = BAND_COLORS[b.status] || BAND_COLORS.UNKNOWN;
          return (
            <div
              key={idx}
              className={`flex items-center gap-2 rounded-lg border px-2.5 py-1.5 text-[11px] transition-colors ${
                active
                  ? `${style.bg} ${style.border} ${style.text} font-semibold shadow-2xs`
                  : 'border-slate-100 bg-slate-50/60 text-slate-600'
              }`}
            >
              <span className={`h-2.5 w-2.5 shrink-0 rounded-full ${style.dot}`} />
              <div className="min-w-0 flex-1">
                <span className="font-semibold tabular-nums">{formatBandBounds(b, unit)}</span>
                <span className="mx-1 opacity-60">·</span>
                <span className="truncate">{isFr ? b.label_fr : b.label_en}</span>
              </div>
              {active && (
                <span className="shrink-0 rounded-full bg-white/80 px-1.5 py-0.5 text-[10px] font-bold">
                  {isFr ? 'Actuel' : 'Current'}
                </span>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
