import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Check, CheckCircle2, History } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { AlertRecord, AlertTransitionRecord } from '../types/api';
import { StatusBadge } from '../components/StatusBadge';
import { formatDate } from '../i18n';

export const AlertsPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const qc = useQueryClient();
  const [tab, setTab] = useState<'active' | 'all' | 'history'>('active');

  const activeQ = useQuery({
    queryKey: ['alerts-active'],
    queryFn: () => apiRequest<AlertRecord[]>('/alerts/active'),
  });
  const allQ = useQuery({
    queryKey: ['alerts-all'],
    queryFn: () => apiRequest<AlertRecord[]>('/alerts'),
  });
  const historyQ = useQuery({
    queryKey: ['alerts-history'],
    queryFn: () => apiRequest<AlertTransitionRecord[]>('/alerts/history'),
  });

  const ackMut = useMutation({
    mutationFn: ({ id, note }: { id: string; note: string | null }) =>
      apiRequest(`/alerts/${id}/acknowledge`, {
        method: 'POST',
        body: JSON.stringify({ note }),
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['alerts-active'] });
      qc.invalidateQueries({ queryKey: ['alerts-all'] });
    },
  });

  const resolveMut = useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      apiRequest(`/alerts/${id}/resolve`, {
        method: 'POST',
        body: JSON.stringify({ reason }),
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['alerts-active'] });
      qc.invalidateQueries({ queryKey: ['alerts-all'] });
      qc.invalidateQueries({ queryKey: ['alerts-history'] });
    },
  });

  const displayedAlerts = tab === 'active' ? activeQ.data || [] : allQ.data || [];

  const handleResolve = (id: string) => {
    const reason = window.prompt(t('alerts.resolvePrompt'));
    if (reason && reason.trim()) {
      resolveMut.mutate({ id, reason: reason.trim() });
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{t('alerts.title')}</h1>
        <p className="mt-1 text-sm text-slate-600">{t('alerts.subtitle')}</p>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3">
        <button
          type="button"
          onClick={() => setTab('active')}
          className={`rounded-lg px-3.5 py-2 text-xs font-semibold ${
            tab === 'active' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          {t('alerts.activeTab')} ({activeQ.data?.length || 0})
        </button>
        <button
          type="button"
          onClick={() => setTab('all')}
          className={`rounded-lg px-3.5 py-2 text-xs font-semibold ${
            tab === 'all' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          {t('alerts.allTab')} ({allQ.data?.length || 0})
        </button>
        <button
          type="button"
          onClick={() => setTab('history')}
          className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-semibold ${
            tab === 'history' ? 'bg-navy-900 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          <History className="h-3.5 w-3.5" />
          {t('alerts.historyTab')} ({historyQ.data?.length || 0})
        </button>
      </div>

      {tab !== 'history' ? (
        <div className="space-y-3.5">
          {displayedAlerts.length === 0 ? (
            <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-xs text-emerald-800">
              <CheckCircle2 className="h-4 w-4 shrink-0" />
              {t('overview.noActiveAlerts')}
            </div>
          ) : (
            displayedAlerts.map((a) => (
              <div
                key={a.id}
                className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-bold text-slate-900">
                        {isFr ? a.title_fr : a.title_en}
                      </span>
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-semibold uppercase text-slate-600">
                        {a.alert_type} · {a.state}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-700">{isFr ? a.message_fr : a.message_en}</p>
                  </div>
                  <StatusBadge status={a.severity} size="md" />
                </div>

                <p className="text-xs leading-relaxed text-slate-600">
                  {isFr ? a.explanation_fr : a.explanation_en}
                </p>

                <div className="grid grid-cols-1 gap-2 sm:grid-cols-3 rounded-lg bg-slate-50 border border-slate-200 p-3 text-[11px] text-slate-600">
                  <div>
                    <span className="font-semibold text-slate-800">{t('alerts.firstDetected')}: </span>
                    {formatDate(a.first_detected_at, true)}
                  </div>
                  <div>
                    <span className="font-semibold text-slate-800">{t('alerts.lastConfirmed')}: </span>
                    {formatDate(a.last_confirmed_at, true)}
                  </div>
                  <div>
                    <span className="font-semibold text-slate-800">{t('alerts.confirmations')}: </span>
                    {a.confirmation_count}
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                  <span>Ref: {a.scientific_reference}</span>
                  {a.is_active && (
                    <div className="flex items-center gap-2">
                      {!a.acknowledged_at && (
                        <button
                          type="button"
                          onClick={() => ackMut.mutate({ id: a.id, note: null })}
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                        >
                          <Check className="h-3.5 w-3.5" />
                          {t('alerts.acknowledge')}
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={() => handleResolve(a.id)}
                        className="rounded-lg bg-navy-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-navy-800"
                      >
                        {t('alerts.resolve')}
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      ) : (
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          {!historyQ.data?.length ? (
            <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-200 text-slate-500">
                  <tr>
                    <th className="py-2 pr-3">{t('measurements.date')}</th>
                    <th className="py-2 pr-3">From</th>
                    <th className="py-2 pr-3">To</th>
                    <th className="py-2 pr-3">Reason</th>
                    <th className="py-2">Quality Note</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {historyQ.data.map((tr) => (
                    <tr key={tr.id}>
                      <td className="py-2 pr-3 whitespace-nowrap">{formatDate(tr.transitioned_at, true)}</td>
                      <td className="py-2 pr-3"><StatusBadge status={tr.from_state} /></td>
                      <td className="py-2 pr-3"><StatusBadge status={tr.to_state} /></td>
                      <td className="py-2 pr-3 text-slate-700">{tr.reason}</td>
                      <td className="py-2 text-slate-500">{tr.data_quality_note || '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </div>
  );
};
