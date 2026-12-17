import React from 'react';
import { useTranslation } from 'react-i18next';
import {
  X,
  AlertTriangle,
  ArrowRight,
  BookOpen,
  Calculator,
  ShieldCheck,
  Info,
  HelpCircle,
  TrendingUp,
  Stethoscope,
} from 'lucide-react';
import type { IndicatorSnapshotItem } from '../types/api';
import { ConfidenceBadge, StatusBadge } from './StatusBadge';
import { LatexFormula } from './LatexFormula';
import { ReferenceRangeGauge } from './ReferenceRangeGauge';
import { VariableEvolutionPanel, type EvolutionPoint } from './charts/VariableEvolutionPanel';
import { INDICATOR_EDUCATION } from '../data/indicatorEducation';
import { RAW_METRIC_EDUCATION } from '../data/overviewMetricEducation';
import { formatClinicalLabel, formatDate, formatNumber } from '../i18n';

interface Props {
  indicator: IndicatorSnapshotItem | null;
  onClose: () => void;
  evolutionPoints?: EvolutionPoint[];
  evolutionColor?: string;
  actionLink?: { label: string; onClick: () => void } | null;
}

export const IndicatorDetailModal: React.FC<Props> = ({
  indicator,
  onClose,
  evolutionPoints,
  evolutionColor = '#0D9488',
  actionLink,
}) => {
  const { t, i18n } = useTranslation();
  if (!indicator) return null;
  const isFr = i18n.language === 'fr';
  const title = isFr ? indicator.name_fr : indicator.name;
  const statusLabel = isFr ? indicator.status_label_fr : indicator.status_label_en;
  const explanation = isFr ? indicator.explanation_fr : indicator.explanation_en;
  const limitations = isFr ? indicator.limitations_fr : indicator.limitations;
  const edu = INDICATOR_EDUCATION[indicator.indicator_id] || RAW_METRIC_EDUCATION[indicator.indicator_id];
  const latexFormula = edu ? (isFr ? edu.latexFr : edu.latexEn) : '';
  const hasFormula = Boolean(latexFormula.trim() || (indicator.formula && indicator.formula.trim()));

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
    >
      <div className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl bg-white shadow-2xl border border-slate-200">
        {/* Header */}
        <div className="sticky top-0 z-30 flex items-start justify-between gap-4 border-b border-slate-200 bg-navy-900 px-6 py-4 text-white">
          <div>
            <p className="text-xs uppercase tracking-wider text-teal-300">
              {t(`indicators.categories.${indicator.category}`, {
                defaultValue: indicator.category.replace(/_/g, ' '),
              })}
            </p>
            <h3 className="mt-0.5 text-lg font-bold">{title}</h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-300 hover:bg-white/10 hover:text-white"
            aria-label={t('common.close')}
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-5 p-6 text-sm">
          {/* Current Value & Status */}
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-slate-50 p-4 border border-slate-200">
            <div>
              <div className="text-3xl font-bold text-slate-900 tabular-nums">
                {indicator.value !== null
                  ? `${formatNumber(indicator.value, 3)}${indicator.unit ? ` ${indicator.unit}` : ''}`
                  : '—'}
              </div>
              <p className="mt-1 text-xs font-medium text-slate-600">{statusLabel}</p>
              {indicator.observation_date && (
                <p className="mt-0.5 text-[11px] text-slate-400">
                  {formatDate(indicator.observation_date, true)}
                </p>
              )}
            </div>
            <div className="flex flex-col items-end gap-2">
              <StatusBadge status={indicator.status} size="md" />
              <ConfidenceBadge level={indicator.confidence} />
            </div>
          </div>

          {/* Visual Reference Spectrum Gauge ("Nuancier" Vert / Jaune / Orange / Rouge) */}
          <ReferenceRangeGauge
            value={indicator.value}
            unit={indicator.unit}
            bands={indicator.reference_bands || []}
            isFr={isFr}
          />

          {/* Longitudinal Evolution Graph (when historical data is available) */}
          {evolutionPoints && evolutionPoints.length > 0 && (
            <VariableEvolutionPanel
              title={isFr ? `Évolution — ${title}` : `Evolution — ${title}`}
              unit={indicator.unit}
              points={evolutionPoints}
              color={evolutionColor}
            />
          )}

          {/* Formula (LaTeX via KaTeX — shown only for calculated formulas) */}
          {hasFormula && (
            <div className="space-y-2">
              <h4 className="flex items-center gap-2 font-semibold text-slate-900">
                <Calculator className="h-4 w-4 text-teal-600" /> {t('indicators.formula')}
              </h4>
              <LatexFormula latex={latexFormula} fallback={indicator.formula} />
              {explanation && <p className="text-xs leading-relaxed text-slate-600">{explanation}</p>}
            </div>
          )}

          {/* Hardcoded Educational Guide: Meaning, Causes & General Recommendations */}
          {edu && (
            <div className="space-y-3.5">
              {/* What it measures */}
              <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-1.5">
                <h4 className="flex items-center gap-2 text-xs font-bold uppercase tracking-wide text-navy-900">
                  <Info className="h-4 w-4 text-teal-600" />
                  {isFr ? 'Ce que mesure ce paramètre' : 'What this parameter measures'}
                </h4>
                <p className="text-xs leading-relaxed text-slate-700">
                  {isFr ? edu.whatItMeasures.fr : edu.whatItMeasures.en}
                </p>
              </div>

              <div className="grid grid-cols-1 gap-3.5 md:grid-cols-2">
                {/* Drivers / Causes */}
                <div className="rounded-xl border border-amber-200/80 bg-amber-50/40 p-4 space-y-2">
                  <h4 className="flex items-center gap-2 text-xs font-bold uppercase tracking-wide text-amber-900">
                    <HelpCircle className="h-4 w-4 text-amber-600 shrink-0" />
                    {isFr ? 'À quoi cela peut être dû (facteurs courants)' : 'Common drivers & causes'}
                  </h4>
                  <ul className="space-y-1.5 text-xs leading-relaxed text-slate-700">
                    {(isFr ? edu.causes.fr : edu.causes.en).map((item, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-500" />
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Evidence-based general recommendations */}
                <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/40 p-4 space-y-2">
                  <h4 className="flex items-center gap-2 text-xs font-bold uppercase tracking-wide text-emerald-900">
                    <TrendingUp className="h-4 w-4 text-emerald-600 shrink-0" />
                    {isFr
                      ? "Recommandations générales d'amélioration"
                      : 'General evidence-based improvement levers'}
                  </h4>
                  <ul className="space-y-1.5 text-xs leading-relaxed text-slate-700">
                    {(isFr ? edu.levers.fr : edu.levers.en).map((item, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-500" />
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Clinical perspective */}
              <div className="rounded-xl border border-sky-200/80 bg-sky-50/50 p-3.5 text-xs leading-relaxed text-sky-950 flex items-start gap-2.5">
                <Stethoscope className="mt-0.5 h-4 w-4 shrink-0 text-sky-700" />
                <div>
                  <span className="font-semibold">
                    {isFr ? 'Repère informatif de suivi : ' : 'Informational follow-up context: '}
                  </span>
                  {isFr ? edu.whenToDiscuss.fr : edu.whenToDiscuss.en}
                </div>
              </div>
            </div>
          )}

          {/* Inputs Used */}
          {Object.keys(indicator.inputs_used || {}).length > 0 && (
            <div className="space-y-1.5">
              <h4 className="font-semibold text-slate-900">{t('indicators.inputsUsed')}</h4>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                {Object.entries(indicator.inputs_used).map(([k, v]) => (
                  <div key={k} className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
                    <div className="text-[11px] text-slate-500">{formatClinicalLabel(k)}</div>
                    <div className="font-semibold text-slate-900 tabular-nums">{String(v)}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Missing Inputs */}
          {indicator.missing_inputs?.length > 0 && (
            <div className="rounded-xl border border-amber-200 bg-amber-50 p-3.5 text-xs text-amber-900">
              <strong className="block mb-1">{t('indicators.missingInputs')}:</strong>
              {indicator.missing_inputs.map((m) => formatClinicalLabel(m)).join(', ')}
            </div>
          )}

          {/* Warnings */}
          {indicator.warnings?.length > 0 && (
            <div className="rounded-xl border border-orange-200 bg-orange-50 p-3.5 text-xs text-orange-900 space-y-1">
              <div className="flex items-center gap-1.5 font-semibold">
                <AlertTriangle className="h-4 w-4" /> {t('indicators.warnings')}
              </div>
              {indicator.warnings.map((w, idx) => (
                <p key={idx}>• {w}</p>
              ))}
            </div>
          )}

          {/* Limitations */}
          {limitations && (
            <div className="space-y-1.5">
              <h4 className="flex items-center gap-2 font-semibold text-slate-900">
                <ShieldCheck className="h-4 w-4 text-slate-600" /> {t('indicators.limitations')}
              </h4>
              <p className="text-xs leading-relaxed text-slate-600">{limitations}</p>
            </div>
          )}

          {/* Reference */}
          {indicator.scientific_reference && (
            <div className="space-y-1.5 border-t border-slate-200 pt-4">
              <h4 className="flex items-center gap-2 font-semibold text-slate-900">
                <BookOpen className="h-4 w-4 text-navy-700" /> {t('indicators.reference')}
              </h4>
              <p className="text-xs text-slate-600">{indicator.scientific_reference}</p>
            </div>
          )}

          {/* Optional direct navigation link to full section */}
          {actionLink && (
            <div className="flex justify-end border-t border-slate-200 pt-4">
              <button
                type="button"
                onClick={() => {
                  onClose();
                  actionLink.onClick();
                }}
                className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800"
              >
                {actionLink.label}
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

