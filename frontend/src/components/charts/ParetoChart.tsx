import React from 'react';
import {
  CartesianGrid,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from 'recharts';

interface ParetoPoint {
  target_weight_kg: number;
  target_fat_mass_kg: number;
  target_ffm_kg: number;
  target_body_fat_pct: number;
  obj_lean_loss_kg: number;
  tradeoff_note_en: string;
}

export const ParetoChart: React.FC<{ points: ParetoPoint[] }> = ({ points }) => {
  if (!points || points.length === 0) return null;

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 12, right: 20, bottom: 20, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
          <XAxis
            type="number"
            dataKey="target_fat_mass_kg"
            name="Target Fat Mass"
            unit=" kg"
            tick={{ fontSize: 11, fill: '#475569' }}
            label={{ value: 'Target Fat Mass (kg)', position: 'insideBottom', offset: -10, fontSize: 11, fill: '#475569' }}
          />
          <YAxis
            type="number"
            dataKey="target_ffm_kg"
            name="Preserved FFM"
            unit=" kg"
            domain={['auto', 'auto']}
            tick={{ fontSize: 11, fill: '#475569' }}
            label={{ value: 'Preserved FFM (kg)', angle: -90, position: 'insideLeft', fontSize: 11, fill: '#475569' }}
          />
          <ZAxis type="number" dataKey="target_weight_kg" range={[70, 220]} name="Weight (kg)" />
          <Tooltip
            cursor={{ strokeDasharray: '3 3' }}
            content={({ active, payload }) => {
              if (!active || !payload?.length) return null;
              const p = payload[0].payload as ParetoPoint;
              return (
                <div className="rounded-lg border border-slate-200 bg-white p-3 text-xs shadow-lg max-w-xs">
                  <div className="font-bold text-navy-900">Weight: {p.target_weight_kg} kg ({p.target_body_fat_pct}% BF)</div>
                  <div className="mt-1 text-slate-700">Fat Mass: {p.target_fat_mass_kg} kg | FFM: {p.target_ffm_kg} kg</div>
                  <div className="mt-1 text-slate-500">{p.tradeoff_note_en}</div>
                </div>
              );
            }}
          />
          <Scatter name="Pareto Frontier" data={points} fill="#0D9488" />
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
};
