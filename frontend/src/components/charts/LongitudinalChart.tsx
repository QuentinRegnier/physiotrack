import React from 'react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { formatDate } from '../../i18n';

interface Point {
  date: string;
  mean?: number;
  value?: number;
  smoothed?: number | null;
}

interface EventAnnotation {
  date: string;
  title: string;
  event_type: string;
}

interface Props {
  title: string;
  unit?: string;
  data: Point[];
  showSmoothed?: boolean;
  annotations?: EventAnnotation[];
  color?: string;
}

export const LongitudinalChart: React.FC<Props> = ({
  title,
  unit = '',
  data,
  showSmoothed = false,
  annotations = [],
  color = '#0D9488',
}) => {
  const chartData = data.map((p) => ({
    label: formatDate(p.date),
    iso: p.date.slice(0, 10),
    value: p.value ?? p.mean ?? null,
    smoothed: p.smoothed ?? null,
  }));

  if (chartData.length === 0) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h3 className="text-sm font-semibold text-slate-900">{title}</h3>
        <p className="mt-6 text-center text-xs text-slate-400">No dated observations recorded yet.</p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 sm:p-5 shadow-xs">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-900">
          {title} {unit ? <span className="text-xs font-normal text-slate-500">({unit})</span> : null}
        </h3>
        <span className="text-xs text-slate-400">{chartData.length} pts</span>
      </div>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData} margin={{ top: 10, right: 16, left: -10, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
            <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#64748B' }} />
            <YAxis tick={{ fontSize: 11, fill: '#64748B' }} domain={['auto', 'auto']} />
            <Tooltip
              contentStyle={{
                borderRadius: 10,
                borderColor: '#CBD5E1',
                fontSize: 12,
              }}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Line
              type="monotone"
              dataKey="value"
              name={unit ? `${title} (${unit})` : title}
              stroke={color}
              strokeWidth={2.2}
              dot={{ r: 3.5, fill: color }}
              activeDot={{ r: 5.5 }}
            />
            {showSmoothed && (
              <Line
                type="monotone"
                dataKey="smoothed"
                name="Rolling Average"
                stroke="#0B1F3A"
                strokeDasharray="5 5"
                strokeWidth={2}
                dot={false}
                connectNulls
              />
            )}
            {annotations.map((ev, idx) => {
              const matched = chartData.find((d) => d.iso === ev.date.slice(0, 10));
              if (!matched) return null;
              return (
                <ReferenceLine
                  key={idx}
                  x={matched.label}
                  stroke="#F59E0B"
                  strokeDasharray="3 3"
                  label={{ value: ev.title, position: 'top', fill: '#B45309', fontSize: 10 }}
                />
              );
            })}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
