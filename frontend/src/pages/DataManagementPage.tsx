import React, { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { CheckCircle2, Download, FileText, Trash2, Upload } from 'lucide-react';
import { apiRequest, downloadFile } from '../services/api';
import { useAuth } from '../hooks/useAuth';
import { PdfExportButton } from '../components/PdfExportButton';

interface PreviewResult {
  format_type: string;
  measurements: Array<Record<string, unknown>>;
  body_composition: Array<Record<string, unknown>>;
  labs: Array<Record<string, unknown>>;
  warnings: string[];
}

export const DataManagementPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const isFr = i18n.language === 'fr';
  const { logout } = useAuth();
  const qc = useQueryClient();

  const [formatType, setFormatType] = useState<'csv' | 'json' | 'renpho_csv'>('renpho_csv');
  const [filename, setFilename] = useState('import.csv');
  const [content, setContent] = useState('');
  const [preview, setPreview] = useState<PreviewResult | null>(null);
  const [commitSuccess, setCommitSuccess] = useState<string | null>(null);
  const [errMsg, setErrMsg] = useState<string | null>(null);

  const previewMut = useMutation({
    mutationFn: () =>
      apiRequest<PreviewResult>('/import/preview', {
        method: 'POST',
        body: JSON.stringify({ format_type: formatType, content }),
      }),
    onSuccess: (res) => {
      setPreview(res);
      setCommitSuccess(null);
      setErrMsg(null);
    },
    onError: (e: Error) => setErrMsg(e.message),
  });

  const commitMut = useMutation({
    mutationFn: () => {
      if (!preview) throw new Error('Preview required before saving');
      return apiRequest<{ records_imported: number }>('/import/commit', {
        method: 'POST',
        body: JSON.stringify({
          format_type: formatType,
          filename,
          measurements: preview.measurements,
          body_composition: preview.body_composition,
          labs: preview.labs,
          warnings: preview.warnings,
        }),
      });
    },
    onSuccess: (res) => {
      setCommitSuccess(`Imported ${res.records_imported} verified records successfully.`);
      setPreview(null);
      setContent('');
      qc.invalidateQueries();
    },
    onError: (e: Error) => setErrMsg(e.message),
  });

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setFilename(file.name);
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === 'string') setContent(reader.result);
    };
    reader.readAsText(file);
  };

  const handleDownload = async (path: string, name: string) => {
    setErrMsg(null);
    try {
      await downloadFile(path, name);
    } catch (e: unknown) {
      setErrMsg(e instanceof Error ? e.message : t('common.error'));
    }
  };

  const handleGdprDelete = async () => {
    const confirmed = window.confirm(
      'PERMANENT ACTION: Delete your account and ALL physiological, laboratory, body composition, and alert records?'
    );
    if (!confirmed) return;
    try {
      await apiRequest('/users/me', { method: 'DELETE' });
      await logout();
    } catch (e: unknown) {
      setErrMsg(e instanceof Error ? e.message : t('common.error'));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{t('dataMgmt.title')}</h1>
        <p className="mt-1 text-sm text-slate-600">{t('dataMgmt.subtitle')}</p>
      </div>

      {errMsg && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-3.5 text-xs text-red-700">{errMsg}</div>
      )}
      {commitSuccess && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-3.5 text-xs text-emerald-800">
          <CheckCircle2 className="h-4 w-4 shrink-0" />
          {commitSuccess}
        </div>
      )}

      {/* Structured Import with Mandatory Verification */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <Upload className="h-4 w-4 text-teal-600" />
          {t('dataMgmt.importTitle')}
        </h2>

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
          <label className="text-xs font-medium text-slate-700">
            {t('dataMgmt.format')}
            <select
              value={formatType}
              onChange={(e) => setFormatType(e.target.value as 'csv' | 'json' | 'renpho_csv')}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="renpho_csv">RENPHO MorphoScan CSV</option>
              <option value="csv">Standard PhysioTrack CSV</option>
              <option value="json">PhysioTrack JSON Backup</option>
            </select>
          </label>
          <label className="text-xs font-medium text-slate-700">
            Upload File
            <input
              type="file"
              accept=".csv,.json,.txt"
              onChange={handleFileUpload}
              className="mt-1 block w-full text-xs text-slate-600 file:mr-3 file:rounded-lg file:border-0 file:bg-slate-100 file:px-3 file:py-2 file:font-semibold file:text-navy-900 hover:file:bg-slate-200"
            />
          </label>
        </div>

        <textarea
          rows={5}
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Paste CSV or JSON content here, or select a file above..."
          className="w-full rounded-lg border border-slate-300 p-3 font-mono text-xs"
        />

        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            disabled={!content.trim() || previewMut.isPending}
            onClick={() => previewMut.mutate()}
            className="rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            {t('dataMgmt.previewBtn')}
          </button>

          {preview && (
            <button
              type="button"
              disabled={commitMut.isPending}
              onClick={() => commitMut.mutate()}
              className="rounded-xl bg-teal-700 px-4 py-2 text-xs font-semibold text-white hover:bg-teal-800 disabled:opacity-50"
            >
              {t('dataMgmt.commitBtn')} (
              {preview.measurements.length + preview.body_composition.length + preview.labs.length})
            </button>
          )}
        </div>

        {preview && (
          <div className="rounded-xl border border-teal-200 bg-teal-50/50 p-4 text-xs space-y-2">
            <div className="font-bold text-navy-900">
              Preview: {preview.measurements.length} measurements · {preview.body_composition.length} body composition ·{' '}
              {preview.labs.length} labs
            </div>
            {preview.warnings.length > 0 && (
              <ul className="list-disc pl-4 text-amber-900">
                {preview.warnings.map((w, idx) => (
                  <li key={idx}>{w}</li>
                ))}
              </ul>
            )}
          </div>
        )}
      </section>

      {/* Export & Bilingual PDF Reports */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-4">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900">
          <Download className="h-4 w-4 text-navy-700" />
          {t('dataMgmt.exportTitle')}
        </h2>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <button
            type="button"
            onClick={() => handleDownload('/export/json', 'physiotrack-export.json')}
            className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-3 text-xs font-semibold text-slate-800 hover:bg-slate-50"
          >
            <Download className="h-4 w-4 text-teal-600" />
            {t('dataMgmt.downloadJson')}
          </button>
          <button
            type="button"
            onClick={() => handleDownload('/export/csv', 'physiotrack-export.csv')}
            className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-3 text-xs font-semibold text-slate-800 hover:bg-slate-50"
          >
            <Download className="h-4 w-4 text-teal-600" />
            {t('dataMgmt.downloadCsv')}
          </button>
          <button
            type="button"
            onClick={() => handleDownload('/export/pdf?lang=en', 'physiotrack-report-en.pdf')}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-navy-900 px-4 py-3 text-xs font-semibold text-white hover:bg-navy-800"
          >
            <FileText className="h-4 w-4" />
            {t('dataMgmt.downloadPdfEn')}
          </button>
          <button
            type="button"
            onClick={() => handleDownload('/export/pdf?lang=fr', 'physiotrack-report-fr.pdf')}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-teal-700 px-4 py-3 text-xs font-semibold text-white hover:bg-teal-800"
          >
            <FileText className="h-4 w-4" />
            {t('dataMgmt.downloadPdfFr')}
          </button>
        </div>

        <div className="border-t border-slate-100 pt-4 space-y-2.5">
          <div className="text-xs font-semibold text-slate-600">
            {isFr
              ? 'Rapports PDF thématiques par section (avec courbes temporelles & intervalles de temps) :'
              : 'Section-Specific PDF Reports (with time-scaled charts & elapsed intervals):'}
          </div>
          <div className="flex flex-wrap gap-2.5">
            <PdfExportButton
              section="labs"
              label={isFr ? 'PDF — Résultats biologiques' : 'PDF — Laboratory Results'}
            />
            <PdfExportButton
              section="measurements"
              label={isFr ? 'PDF — Mesures' : 'PDF — Measurements'}
            />
            <PdfExportButton
              section="body_composition"
              label={isFr ? 'PDF — Composition corporelle' : 'PDF — Body Composition'}
            />
            <PdfExportButton
              section="cardiovascular"
              label={isFr ? 'PDF — Cardiovasculaire' : 'PDF — Cardiovascular'}
            />
          </div>
        </div>
      </section>

      {/* GDPR Account Deletion */}
      <section className="rounded-xl border border-red-200 bg-red-50/60 p-5 space-y-3">
        <h2 className="text-sm font-bold text-red-900">{t('dataMgmt.gdprTitle')}</h2>
        <p className="text-xs text-red-800">{t('auth.gdprConsent')}</p>
        <button
          type="button"
          onClick={handleGdprDelete}
          className="inline-flex items-center gap-1.5 rounded-xl bg-red-700 px-4 py-2 text-xs font-semibold text-white hover:bg-red-800"
        >
          <Trash2 className="h-4 w-4" />
          {t('dataMgmt.deleteAccount')}
        </button>
      </section>
    </div>
  );
};
