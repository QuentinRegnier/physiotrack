import React, { useEffect, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { History, Info, Save } from 'lucide-react';
import { apiRequest } from '../services/api';
import type { UserProfile } from '../types/api';
import { formatDate } from '../i18n';

interface ProfileHistoryItem {
  id: string;
  recorded_at: string;
  snapshot: Record<string, unknown>;
}

const EMPTY_PROFILE: UserProfile = {
  date_of_birth: null,
  biological_sex: 'not_provided',
  gender_identity: '',
  height_cm: null,
  ethnicity_reference: 'not_provided',
  country_code: '',
  european_risk_region: 'not_provided',
  smoking_status: 'not_provided',
  family_cvd_history: 'not_provided',
  family_metabolic_history: 'not_provided',
  hypertension_status: 'not_provided',
  diabetes_status: 'not_provided',
  sleep_apnea_status: 'not_provided',
  prior_cvd_status: 'not_provided',
  allergies: '',
  medical_history_summary: '',
  notes: '',
};

export const ProfilePage: React.FC = () => {
  const { t } = useTranslation();
  const qc = useQueryClient();
  const [form, setForm] = useState<UserProfile>(EMPTY_PROFILE);
  const [savedMsg, setSavedMsg] = useState(false);

  const profileQ = useQuery({
    queryKey: ['profile'],
    queryFn: () => apiRequest<UserProfile>('/profile'),
  });
  const historyQ = useQuery({
    queryKey: ['profile-history'],
    queryFn: () => apiRequest<ProfileHistoryItem[]>('/profile/history'),
  });

  useEffect(() => {
    if (profileQ.data) {
      setForm({
        ...EMPTY_PROFILE,
        ...profileQ.data,
        gender_identity: profileQ.data.gender_identity || '',
        country_code: profileQ.data.country_code || '',
        allergies: profileQ.data.allergies || '',
        medical_history_summary: profileQ.data.medical_history_summary || '',
        notes: profileQ.data.notes || '',
      });
    }
  }, [profileQ.data]);

  const saveMut = useMutation({
    mutationFn: (payload: UserProfile) =>
      apiRequest<UserProfile>('/profile', {
        method: 'PUT',
        body: JSON.stringify({
          ...payload,
          date_of_birth: payload.date_of_birth || null,
          gender_identity: payload.gender_identity || null,
          country_code: payload.country_code || null,
          allergies: payload.allergies || null,
          medical_history_summary: payload.medical_history_summary || null,
          notes: payload.notes || null,
        }),
      }),
    onSuccess: () => {
      setSavedMsg(true);
      qc.invalidateQueries({ queryKey: ['profile'] });
      qc.invalidateQueries({ queryKey: ['profile-history'] });
      setTimeout(() => setSavedMsg(false), 3500);
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    saveMut.mutate(form);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{t('profile.title')}</h1>
        <p className="mt-1 text-sm text-slate-600">{t('profile.subtitle')}</p>
      </div>

      <div className="flex items-start gap-2.5 rounded-xl border border-teal-200 bg-teal-50 p-3.5 text-xs text-teal-900">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-teal-700" />
        <span>{t('profile.sexCaveat')}</span>
      </div>

      <form onSubmit={handleSubmit} className="rounded-xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-5">
        {saveMut.isError && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            {(saveMut.error as Error).message}
          </div>
        )}
        {savedMsg && (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
            {t('profile.saved')}
          </div>
        )}

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <label className="text-xs font-medium text-slate-700">
            {t('profile.dob')}
            <input
              type="date"
              value={form.date_of_birth || ''}
              onChange={(e) => setForm({ ...form, date_of_birth: e.target.value || null })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('profile.biologicalSex')}
            <select
              value={form.biological_sex}
              onChange={(e) => setForm({ ...form, biological_sex: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="not_provided">{t('discrete.not_provided')}</option>
              <option value="male">{t('discrete.male')}</option>
              <option value="female">{t('discrete.female')}</option>
              <option value="intersex">{t('discrete.intersex')}</option>
              <option value="unknown">{t('discrete.unknown')}</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('profile.genderIdentity')}
            <input
              type="text"
              value={form.gender_identity || ''}
              onChange={(e) => setForm({ ...form, gender_identity: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('profile.heightCm')}
            <input
              type="number"
              step="0.1"
              min={50}
              max={260}
              value={form.height_cm ?? ''}
              onChange={(e) =>
                setForm({ ...form, height_cm: e.target.value ? parseFloat(e.target.value) : null })
              }
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('profile.ethnicity')}
            <select
              value={form.ethnicity_reference}
              onChange={(e) => setForm({ ...form, ethnicity_reference: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="not_provided">{t('discrete.not_provided')}</option>
              <option value="european">European</option>
              <option value="south_asian">South Asian</option>
              <option value="east_asian">East Asian</option>
              <option value="african">African / Afro-Caribbean</option>
              <option value="hispanic_latino">Hispanic / Latino</option>
              <option value="middle_eastern">Middle Eastern</option>
              <option value="mixed_other">Mixed / Other</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('profile.countryCode')}
            <input
              type="text"
              maxLength={8}
              placeholder="FR"
              value={form.country_code || ''}
              onChange={(e) => setForm({ ...form, country_code: e.target.value.toUpperCase() })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>

          <label className="text-xs font-medium text-slate-700 sm:col-span-2">
            {t('profile.escRegion')}
            <select
              value={form.european_risk_region}
              onChange={(e) => setForm({ ...form, european_risk_region: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="not_provided">{t('discrete.not_provided')}</option>
              <option value="low">{t('discrete.low')}</option>
              <option value="moderate">{t('discrete.moderate')}</option>
              <option value="high">{t('discrete.high')}</option>
              <option value="very_high">{t('discrete.very_high')}</option>
              <option value="non_european">{t('discrete.non_european')}</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('profile.smoking')}
            <select
              value={form.smoking_status}
              onChange={(e) => setForm({ ...form, smoking_status: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="not_provided">{t('discrete.not_provided')}</option>
              <option value="never">{t('discrete.never')}</option>
              <option value="former">{t('discrete.former')}</option>
              <option value="current">{t('discrete.current')}</option>
              <option value="unknown">{t('discrete.unknown')}</option>
            </select>
          </label>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 border-t border-slate-100 pt-4">
          {(
            [
              ['profile.familyCvd', 'family_cvd_history'],
              ['profile.familyMetabolic', 'family_metabolic_history'],
              ['profile.hypertension', 'hypertension_status'],
              ['profile.diabetes', 'diabetes_status'],
              ['profile.sleepApnea', 'sleep_apnea_status'],
              ['profile.priorCvd', 'prior_cvd_status'],
            ] as const
          ).map(([labelKey, field]) => (
            <label key={field} className="text-xs font-medium text-slate-700">
              {t(labelKey)}
              <select
                value={form[field]}
                onChange={(e) => setForm({ ...form, [field]: e.target.value })}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="not_provided">{t('discrete.not_provided')}</option>
                <option value="no">{t('discrete.no')}</option>
                <option value="yes">{t('discrete.yes')}</option>
                <option value="unknown">{t('discrete.unknown')}</option>
              </select>
            </label>
          ))}
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 border-t border-slate-100 pt-4">
          <label className="text-xs font-medium text-slate-700">
            {t('profile.allergies')}
            <textarea
              rows={2}
              value={form.allergies || ''}
              onChange={(e) => setForm({ ...form, allergies: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>
          <label className="text-xs font-medium text-slate-700">
            {t('profile.medicalSummary')}
            <textarea
              rows={2}
              value={form.medical_history_summary || ''}
              onChange={(e) => setForm({ ...form, medical_history_summary: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>
          <label className="text-xs font-medium text-slate-700 sm:col-span-2">
            {t('provenance.notes')}
            <textarea
              rows={2}
              value={form.notes || ''}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </label>
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saveMut.isPending}
            className="inline-flex items-center gap-2 rounded-xl bg-navy-900 px-5 py-2.5 text-sm font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            <Save className="h-4 w-4" />
            {t('profile.save')}
          </button>
        </div>
      </form>

      {/* Profile Change History */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 mb-3">
          <History className="h-4 w-4 text-teal-600" />
          {t('profile.historyTitle')}
        </h2>
        {!historyQ.data?.length ? (
          <p className="text-xs text-slate-500">{t('common.noRecords')}</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-200 text-slate-500">
                <tr>
                  <th className="py-2 pr-3">{t('measurements.date')}</th>
                  <th className="py-2 pr-3">{t('profile.biologicalSex')}</th>
                  <th className="py-2 pr-3">{t('profile.heightCm')}</th>
                  <th className="py-2 pr-3">{t('profile.smoking')}</th>
                  <th className="py-2">{t('profile.escRegion')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {historyQ.data.map((h) => (
                  <tr key={h.id}>
                    <td className="py-2 pr-3 font-medium text-slate-800">{formatDate(h.recorded_at, true)}</td>
                    <td className="py-2 pr-3 text-slate-600">{String(h.snapshot.biological_sex || '—')}</td>
                    <td className="py-2 pr-3 text-slate-600">{String(h.snapshot.height_cm ?? '—')}</td>
                    <td className="py-2 pr-3 text-slate-600">{String(h.snapshot.smoking_status || '—')}</td>
                    <td className="py-2 text-slate-600">{String(h.snapshot.european_risk_region || '—')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
};
