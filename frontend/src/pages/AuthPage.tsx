import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Activity, Lock, ShieldCheck } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { setAppLanguage } from '../i18n';

export const AuthPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const { login, register } = useAuth();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [gdprConsent, setGdprConsent] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const currentLang: 'en' | 'fr' = i18n.language === 'fr' ? 'fr' : 'en';

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (mode === 'register' && !gdprConsent) {
      setError(t('auth.gdprConsent'));
      return;
    }
    setSubmitting(true);
    try {
      if (mode === 'login') {
        await login(email.trim(), password);
      } else {
        await register(email.trim(), password, fullName.trim(), currentLang);
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : t('common.error'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col justify-center bg-gradient-to-br from-navy-950 via-navy-900 to-slate-900 px-4 py-10">
      <div className="mx-auto w-full max-w-md">
        {/* Language bar */}
        <div className="mb-4 flex justify-end">
          <div className="inline-flex rounded-lg border border-white/15 bg-white/10 p-0.5 text-xs font-semibold">
            <button
              type="button"
              onClick={() => setAppLanguage('en')}
              className={`rounded-md px-2.5 py-1 ${
                currentLang === 'en' ? 'bg-teal-600 text-white' : 'text-slate-300 hover:text-white'
              }`}
            >
              EN
            </button>
            <button
              type="button"
              onClick={() => setAppLanguage('fr')}
              className={`rounded-md px-2.5 py-1 ${
                currentLang === 'fr' ? 'bg-teal-600 text-white' : 'text-slate-300 hover:text-white'
              }`}
            >
              FR
            </button>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200/80 bg-white p-7 shadow-2xl">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy-900 text-teal-400">
              <Activity className="h-6 w-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-navy-900">{t('app.name')}</h1>
              <p className="text-xs text-slate-500">{t('app.tagline')}</p>
            </div>
          </div>

          <h2 className="mt-6 text-base font-semibold text-slate-900">
            {mode === 'login' ? t('auth.signInTitle') : t('auth.registerTitle')}
          </h2>

          {error && (
            <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-xs text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-5 space-y-4">
            {mode === 'register' && (
              <label className="block text-xs font-medium text-slate-700">
                {t('auth.fullName')}
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  autoComplete="name"
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-500/20"
                />
              </label>
            )}

            <label className="block text-xs font-medium text-slate-700">
              {t('auth.email')}
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="email"
                className="mt-1 w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-500/20"
              />
            </label>

            <label className="block text-xs font-medium text-slate-700">
              {t('auth.password')}
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-500/20"
              />
            </label>

            {mode === 'register' && (
              <label className="flex items-start gap-2.5 rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600">
                <input
                  type="checkbox"
                  checked={gdprConsent}
                  onChange={(e) => setGdprConsent(e.target.checked)}
                  className="mt-0.5 h-4 w-4 rounded border-slate-300 text-teal-600"
                />
                <span>{t('auth.gdprConsent')}</span>
              </label>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-navy-900 px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-navy-800 disabled:opacity-50"
            >
              <Lock className="h-4 w-4" />
              {submitting
                ? t('common.loading')
                : mode === 'login'
                  ? t('auth.signIn')
                  : t('auth.register')}
            </button>
          </form>

          <div className="mt-4 text-center">
            <button
              type="button"
              onClick={() => {
                setError(null);
                setMode(mode === 'login' ? 'register' : 'login');
              }}
              className="text-xs font-medium text-teal-700 hover:underline"
            >
              {mode === 'login' ? t('auth.switchToRegister') : t('auth.switchToLogin')}
            </button>
          </div>

          <div className="mt-6 space-y-2 border-t border-slate-100 pt-4 text-[11px] text-slate-500">
            <div className="flex items-start gap-2">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
              <span>{t('auth.privacyNote')}</span>
            </div>
            <p className="text-[11px] text-slate-400">{t('app.disclaimerShort')}</p>
          </div>
        </div>
      </div>
    </div>
  );
};
