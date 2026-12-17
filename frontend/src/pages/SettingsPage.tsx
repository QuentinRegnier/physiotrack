import React, { useEffect, useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Save } from 'lucide-react';
import { apiRequest } from '../services/api';
import { useAuth } from '../hooks/useAuth';
import { setAppLanguage } from '../i18n';
import type { UserSettings } from '../types/api';

const DEFAULT_SETTINGS: UserSettings = {
  language: 'en',
  unit_system: 'metric',
  date_format: 'YYYY-MM-DD',
  reference_population: 'european',
  preferred_lipid_unit: 'mmol/L',
  preferred_glucose_unit: 'mmol/L',
  notifications_enabled: true,
};

export const SettingsPage: React.FC = () => {
  const { t } = useTranslation();
  const { settings, refreshSettings } = useAuth();
  const [form, setForm] = useState<UserSettings>(DEFAULT_SETTINGS);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (settings) setForm({ ...DEFAULT_SETTINGS, ...settings });
  }, [settings]);

  const saveMut = useMutation({
    mutationFn: (payload: UserSettings) =>
      apiRequest<UserSettings>('/users/me/settings', {
        method: 'PUT',
        body: JSON.stringify(payload),
      }),
    onSuccess: async (updated) => {
      if (updated.language === 'en' || updated.language === 'fr') {
        setAppLanguage(updated.language);
      }
      await refreshSettings();
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{t('settings.title')}</h1>
        <p className="mt-1 text-sm text-slate-600">{t('settings.subtitle')}</p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          saveMut.mutate(form);
        }}
        className="rounded-xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-5 max-w-3xl"
      >
        {saveMut.isError && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            {(saveMut.error as Error).message}
          </div>
        )}
        {saved && (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
            {t('settings.saved')}
          </div>
        )}

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <label className="text-xs font-medium text-slate-700">
            {t('settings.language')}
            <select
              value={form.language}
              onChange={(e) => setForm({ ...form, language: e.target.value as 'en' | 'fr' })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="en">English</option>
              <option value="fr">Français</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('settings.unitSystem')}
            <select
              value={form.unit_system}
              onChange={(e) => setForm({ ...form, unit_system: e.target.value as 'metric' | 'imperial' })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="metric">{t('settings.metric')}</option>
              <option value="imperial">{t('settings.imperial')}</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('settings.dateFormat')}
            <select
              value={form.date_format}
              onChange={(e) => setForm({ ...form, date_format: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="YYYY-MM-DD">YYYY-MM-DD (ISO)</option>
              <option value="DD/MM/YYYY">DD/MM/YYYY</option>
              <option value="MM/DD/YYYY">MM/DD/YYYY</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('settings.refPopulation')}
            <select
              value={form.reference_population}
              onChange={(e) => setForm({ ...form, reference_population: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="european">European (ESC / WHO)</option>
              <option value="international">International (WHO / ADA / KDIGO)</option>
              <option value="asian">Asian-specific anthropometric references</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('settings.lipidUnit')}
            <select
              value={form.preferred_lipid_unit}
              onChange={(e) =>
                setForm({ ...form, preferred_lipid_unit: e.target.value as 'mmol/L' | 'mg/dL' })
              }
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="mmol/L">mmol/L (SI / European)</option>
              <option value="mg/dL">mg/dL (US)</option>
            </select>
          </label>

          <label className="text-xs font-medium text-slate-700">
            {t('settings.glucoseUnit')}
            <select
              value={form.preferred_glucose_unit}
              onChange={(e) =>
                setForm({ ...form, preferred_glucose_unit: e.target.value as 'mmol/L' | 'mg/dL' })
              }
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="mmol/L">mmol/L (SI / European)</option>
              <option value="mg/dL">mg/dL (US)</option>
            </select>
          </label>
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saveMut.isPending}
            className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-5 py-2.5 text-xs font-semibold text-white hover:bg-navy-800 disabled:opacity-50"
          >
            <Save className="h-4 w-4" />
            {t('settings.save')}
          </button>
        </div>
      </form>
    </div>
  );
};
