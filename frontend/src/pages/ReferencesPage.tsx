import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { BookOpen, ExternalLink, Search } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { ScientificReferenceRecord } from '../types/api';
import { StatusBadge } from '../components/StatusBadge';

export const ReferencesPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const [search, setSearch] = useState('');

  const refsQ = useQuery({
    queryKey: ['references', search],
    queryFn: () =>
      apiRequest<ScientificReferenceRecord[]>(
        search.trim() ? `/references?search=${encodeURIComponent(search.trim())}` : '/references'
      ),
  });

  const refs = refsQ.data || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{t('references.title')}</h1>
        <p className="mt-1 text-sm text-slate-600">{t('references.subtitle')}</p>
      </div>

      {/* Search Bar */}
      <div className="relative">
        <Search className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder={t('references.searchPlaceholder')}
          className="w-full rounded-xl border border-slate-300 bg-white pl-10 pr-4 py-2.5 text-sm shadow-xs focus:border-teal-600 focus:outline-none"
        />
      </div>

      {/* Reference Cards */}
      <div className="space-y-4">
        {refs.map((ref) => (
          <article key={ref.id} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <div className="flex flex-wrap items-center gap-2 text-[11px] font-semibold uppercase tracking-wide text-teal-700">
                  <BookOpen className="h-3.5 w-3.5" />
                  <span>{ref.source_organization}</span>
                  <span>·</span>
                  <span>{ref.publication_year}</span>
                  <span>·</span>
                  <span className="rounded bg-slate-100 px-1.5 py-0.5 text-slate-600">{ref.reference_type}</span>
                </div>
                <h2 className="mt-1 text-sm font-bold text-navy-900">{ref.publication_title}</h2>
                <p className="text-xs text-slate-500">{ref.authors}</p>
              </div>
              <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-[10px] font-semibold text-emerald-800">
                {ref.verification_status}
              </span>
            </div>

            <p className="text-xs leading-relaxed text-slate-600">{ref.applicability_notes}</p>

            <div className="flex flex-wrap items-center gap-3 text-xs text-teal-700">
              {ref.doi && (
                <a
                  href={`https://doi.org/${ref.doi}`}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 hover:underline"
                >
                  DOI: {ref.doi} <ExternalLink className="h-3 w-3" />
                </a>
              )}
              {ref.pmid && (
                <a
                  href={`https://pubmed.ncbi.nlm.nih.gov/${ref.pmid}/`}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 hover:underline"
                >
                  PMID: {ref.pmid} <ExternalLink className="h-3 w-3" />
                </a>
              )}
              {ref.url && (
                <a
                  href={ref.url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 hover:underline"
                >
                  Guideline Source <ExternalLink className="h-3 w-3" />
                </a>
              )}
            </div>

            {ref.thresholds?.length > 0 && (
              <div className="overflow-x-auto border-t border-slate-100 pt-3">
                <table className="w-full text-left text-[11px]">
                  <thead className="text-slate-500">
                    <tr>
                      <th className="py-1 pr-3">Indicator</th>
                      <th className="py-1 pr-3">Category</th>
                      <th className="py-1 pr-3">Sex</th>
                      <th className="py-1 pr-3">Interval</th>
                      <th className="py-1 pr-3">Status</th>
                      <th className="py-1">Label</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {ref.thresholds.map((b) => (
                      <tr key={b.id}>
                        <td className="py-1.5 pr-3 font-semibold text-slate-800">{b.indicator_id}</td>
                        <td className="py-1.5 pr-3 text-slate-600">{b.reference_category}</td>
                        <td className="py-1.5 pr-3 text-slate-600">{b.sex}</td>
                        <td className="py-1.5 pr-3 font-mono text-slate-800">
                          {b.lower_bound ?? '−∞'} to {b.upper_bound ?? '+∞'} {b.unit}
                        </td>
                        <td className="py-1.5 pr-3">
                          <StatusBadge status={b.assigned_status} />
                        </td>
                        <td className="py-1.5 text-slate-700">{isFr ? b.label_fr : b.label_en}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </article>
        ))}
      </div>
    </div>
  );
};
