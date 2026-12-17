import React from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { AlertTriangle, CheckCircle2, ClipboardCheck, Layers, RefreshCw, ShieldAlert } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { AssessmentRecord } from '../types/api';
import { ConfidenceBadge, StatusBadge } from '../components/StatusBadge';
import { formatDate } from '../i18n';

export const RiskAssessmentPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();

  const assessmentQ = useQuery({
    queryKey: ['assessment-latest'],
    queryFn: () => apiRequest<AssessmentRecord>('/assessment/latest'),
  });

  const runMut = useMutation({
    mutationFn: () => apiRequest<AssessmentRecord>('/assessment/run', { method: 'POST' }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assessment-latest'] });
      qc.invalidateQueries({ queryKey: ['alerts-active'] });
    },
  });

  const data = assessmentQ.data;
  const dq = data?.data_quality_report;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">{t('assessment.title')}</h1>
          <p className="mt-1 text-sm text-slate-600">{t('assessment.subtitle')}</p>
        </div>
        <button
          type="button"
          disabled={runMut.isPending}
          onClick={() => runMut.mutate()}
          className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${runMut.isPending ? 'animate-spin' : ''}`} />
          {t('assessment.runNow')}
        </button>
      </div>

      {data && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
          <div className="text-xs text-slate-500">
            {formatDate(data.assessed_at, true)} · {t('overview.completeness')}:{' '}
            <strong className="text-slate-900">
              {dq ? `${Math.round(dq.completeness_score * 100)}%` : '—'}
            </strong>
          </div>
          <div className="flex items-center gap-2">
            <StatusBadge status={data.overall_status} size="md" />
            <ConfidenceBadge level={data.overall_confidence} />
          </div>
        </div>
      )}

      {/* Combined Non-Double-Counting Patterns */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <Layers className="h-4 w-4 text-teal-600" />
          {t('assessment.combinedTitle')} ({data?.combined_findings?.length || 0})
        </h2>
        {!data?.combined_findings?.length ? (
          <div className="flex items-center gap-2 rounded-lg bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-800">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            {t('assessment.noCombined')}
          </div>
        ) : (
          <div className="space-y-3">
            {data.combined_findings.map((f, idx) => (
              <div key={idx} className="rounded-lg border border-amber-200 bg-amber-50/60 p-4 text-xs space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-bold text-slate-900">
                    {String(isFr ? f.title_fr || f.title_en : f.title_en)}
                  </span>
                  <StatusBadge status={String(f.severity || 'WATCH')} />
                </div>
                <p className="text-slate-700">{String(isFr ? f.message_fr || f.message_en : f.message_en)}</p>
                <p className="text-slate-600">{String(isFr ? f.explanation_fr || f.explanation_en : f.explanation_en)}</p>
                <p className="text-[11px] text-slate-500">Ref: {String(f.scientific_reference || '')}</p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Individual Findings */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <ShieldAlert className="h-4 w-4 text-navy-700" />
          {t('assessment.individualTitle')} ({data?.individual_findings?.length || 0})
        </h2>
        {!data?.individual_findings?.length ? (
          <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
        ) : (
          <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
            {data.individual_findings.map((f, idx) => (
              <div key={idx} className="rounded-lg border border-slate-200 p-3.5 text-xs space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-bold text-slate-900">
                    {String(isFr ? f.name_fr || f.name : f.name)}
                  </span>
                  <StatusBadge status={String(f.status || 'WATCH')} />
                </div>
                <div className="font-semibold text-navy-900">
                  {String(f.value)} {String(f.unit || '')}
                </div>
                <div className="text-slate-600">
                  {String(isFr ? f.status_label_fr || f.status_label_en : f.status_label_en)}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Data Quality Audit Report & 5 Uncertainty Dimensions */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
          <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <ClipboardCheck className="h-4 w-4 text-teal-600" />
            {t('assessment.dataQualityTitle')}
          </h2>
          {dq && dq.issues.length > 0 ? (
            <div className="space-y-2">
              {dq.issues.map((iss, idx) => (
                <div
                  key={idx}
                  className={`rounded-lg border p-3 text-xs ${
                    iss.severity === 'error'
                      ? 'border-red-200 bg-red-50 text-red-900'
                      : 'border-amber-200 bg-amber-50 text-amber-900'
                  }`}
                >
                  <div className="flex items-center justify-between font-semibold">
                    <span>{iss.variable}</span>
                    <span className="uppercase text-[10px]">{iss.category}</span>
                  </div>
                  <p className="mt-1">{isFr ? iss.message_fr : iss.message_en}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-emerald-700">{t('assessment.noIssues')}</p>
          )}

          {dq?.uncertainty_dimensions && (
            <div className="pt-3 border-t border-slate-100 space-y-2">
              <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">
                {t('assessment.uncertaintyTitle')}
              </h3>
              {Object.entries(dq.uncertainty_dimensions).map(([dim, note]) => (
                <div key={dim} className="rounded-lg bg-slate-50 border border-slate-200 p-2.5 text-xs">
                  <span className="font-semibold text-navy-900 capitalize">{dim.replace(/_/g, ' ')}: </span>
                  <span className="text-slate-600">{note}</span>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Missing Priority Measurements */}
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
          <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <AlertTriangle className="h-4 w-4 text-amber-600" />
            {t('assessment.missingTitle')} ({data?.missing_priority_data?.length || 0})
          </h2>
          {!data?.missing_priority_data?.length ? (
            <p className="text-xs text-emerald-700">{t('assessment.noIssues')}</p>
          ) : (
            <div className="space-y-2">
              {data.missing_priority_data.map((m) => (
                <div key={m.variable} className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900">{m.variable}</span>
                    <span className="rounded-full bg-navy-900 px-2 py-0.5 text-[10px] font-semibold uppercase text-white">
                      {m.priority}
                    </span>
                  </div>
                  <p className="mt-1 text-slate-600">{isFr ? m.reason_fr : m.reason_en}</p>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
};
