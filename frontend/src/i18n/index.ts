import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import en from './en.json';
import fr from './fr.json';

const storedLang = typeof window !== 'undefined' ? localStorage.getItem('physiotrack_lang') : null;
const browserLang = typeof navigator !== 'undefined' && navigator.language.toLowerCase().startsWith('fr') ? 'fr' : 'en';

i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en },
    fr: { translation: fr },
  },
  lng: storedLang || browserLang || 'en',
  fallbackLng: 'en',
  interpolation: { escapeValue: false },
});

export function setAppLanguage(lang: 'en' | 'fr') {
  localStorage.setItem('physiotrack_lang', lang);
  i18n.changeLanguage(lang);
}

export function formatNumber(value: number | null | undefined, digits = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—';
  const locale = i18n.language === 'fr' ? 'fr-FR' : 'en-US';
  return new Intl.NumberFormat(locale, {
    minimumFractionDigits: 0,
    maximumFractionDigits: digits,
  }).format(value);
}

export function formatDate(iso: string | null | undefined, includeTime = false): string {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const locale = i18n.language === 'fr' ? 'fr-FR' : 'en-US';
  return new Intl.DateTimeFormat(locale, {
    year: 'numeric',
    month: 'short',
    day: '2-digit',
    ...(includeTime ? { hour: '2-digit', minute: '2-digit' } : {}),
  }).format(d);
}

export function formatClinicalLabel(code: string): string {
  const normalized = code.trim();
  if (!normalized) return code;
  const lookups = [
    `labs.markers.${normalized}`,
    `measurements.types.${normalized}`,
    `variables.${normalized}`,
  ];
  for (const key of lookups) {
    if (i18n.exists(key)) {
      return i18n.t(key);
    }
  }
  return normalized.replace(/_/g, ' ');
}

export default i18n;
