import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  Calculator,
  Database,
  FileHeart,
  FlaskConical,
  HeartPulse,
  LayoutDashboard,
  LogOut,
  Menu,
  Ruler,
  Scale,
  Settings,
  ShieldAlert,
  Target,
  User,
  Wifi,
  WifiOff,
  X,
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { useSyncStatus } from '../hooks/useSyncStatus';
import { setAppLanguage } from '../i18n';
import { apiRequest } from '../services/api';

export type NavSection =
  | 'overview'
  | 'profile'
  | 'measurements'
  | 'bodyComposition'
  | 'labs'
  | 'clinical'
  | 'cardiovascular'
  | 'indicators'
  | 'riskAssessment'
  | 'alerts'
  | 'optimization'
  | 'progress'
  | 'references'
  | 'dataManagement'
  | 'settings';

interface NavItem {
  id: NavSection;
  labelKey: string;
  icon: React.ComponentType<{ className?: string }>;
}

const NAV_GROUPS: Array<{ groupKey: string; items: NavItem[] }> = [
  {
    groupKey: 'nav.groupMonitoring',
    items: [
      { id: 'overview', labelKey: 'nav.overview', icon: LayoutDashboard },
      { id: 'progress', labelKey: 'nav.progress', icon: BarChart3 },
      { id: 'alerts', labelKey: 'nav.alerts', icon: AlertTriangle },
    ],
  },
  {
    groupKey: 'nav.groupData',
    items: [
      { id: 'profile', labelKey: 'nav.profile', icon: User },
      { id: 'measurements', labelKey: 'nav.measurements', icon: Ruler },
      { id: 'bodyComposition', labelKey: 'nav.bodyComposition', icon: Scale },
      { id: 'labs', labelKey: 'nav.labs', icon: FlaskConical },
      { id: 'clinical', labelKey: 'nav.clinical', icon: FileHeart },
      { id: 'cardiovascular', labelKey: 'nav.cardiovascular', icon: HeartPulse },
    ],
  },
  {
    groupKey: 'nav.groupAnalysis',
    items: [
      { id: 'indicators', labelKey: 'nav.indicators', icon: Calculator },
      { id: 'riskAssessment', labelKey: 'nav.riskAssessment', icon: ShieldAlert },
      { id: 'optimization', labelKey: 'nav.optimization', icon: Target },
    ],
  },
  {
    groupKey: 'nav.groupSystem',
    items: [
      { id: 'references', labelKey: 'nav.references', icon: BookOpen },
      { id: 'dataManagement', labelKey: 'nav.dataManagement', icon: Database },
      { id: 'settings', labelKey: 'nav.settings', icon: Settings },
    ],
  },
];

const MOBILE_BAR_ITEMS: NavItem[] = [
  { id: 'overview', labelKey: 'nav.overview', icon: LayoutDashboard },
  { id: 'measurements', labelKey: 'nav.measurements', icon: Ruler },
  { id: 'labs', labelKey: 'nav.labs', icon: FlaskConical },
  { id: 'alerts', labelKey: 'nav.alerts', icon: AlertTriangle },
];

interface Props {
  activeSection: NavSection;
  onSelectSection: (section: NavSection) => void;
  activeAlertCount: number;
  children: React.ReactNode;
}

export const AppLayout: React.FC<Props> = ({
  activeSection,
  onSelectSection,
  activeAlertCount,
  children,
}) => {
  const { t, i18n } = useTranslation();
  const { user, logout, refreshSettings } = useAuth();
  const { isOnline } = useSyncStatus();
  const [drawerOpen, setDrawerOpen] = useState(false);

  const currentLang = i18n.language === 'fr' ? 'fr' : 'en';

  const handleToggleLanguage = async (lang: 'en' | 'fr') => {
    setAppLanguage(lang);
    if (isOnline && user) {
      try {
        await apiRequest('/users/me/settings', {
          method: 'PUT',
          body: JSON.stringify({ language: lang }),
        });
        await refreshSettings();
      } catch {
        // local preference already applied
      }
    }
  };

  const handleNavClick = (section: NavSection) => {
    onSelectSection(section);
    setDrawerOpen(false);
  };

  const renderNavGroups = () => (
    <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5" aria-label="Main navigation">
      {NAV_GROUPS.map((group) => (
        <div key={group.groupKey}>
          <div className="px-3 mb-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
            {t(group.groupKey)}
          </div>
          <div className="space-y-0.5">
            {group.items.map((item) => {
              const Icon = item.icon;
              const isActive = activeSection === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => handleNavClick(item.id)}
                  className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-xs font-medium transition-colors ${
                    isActive
                      ? 'bg-teal-600/20 text-teal-300 border border-teal-500/30'
                      : 'text-slate-300 hover:bg-white/5 hover:text-white border border-transparent'
                  }`}
                >
                  <span className="flex items-center gap-2.5 truncate">
                    <Icon className={`h-4 w-4 shrink-0 ${isActive ? 'text-teal-300' : 'text-slate-400'}`} />
                    <span className="truncate">{t(item.labelKey)}</span>
                  </span>
                  {item.id === 'alerts' && activeAlertCount > 0 && (
                    <span className="ml-2 inline-flex min-w-5 items-center justify-center rounded-full bg-red-600 px-1.5 py-0.5 text-[10px] font-bold text-white">
                      {activeAlertCount}
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </nav>
  );

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 bg-navy-900 text-white border-r border-navy-800 shadow-lg z-30">
        <div className="flex items-center gap-2.5 px-5 py-4 border-b border-white/10">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white shadow-sm">
            <Activity className="h-5 w-5" />
          </div>
          <div className="min-w-0">
            <div className="text-base font-bold tracking-tight text-white">{t('app.name')}</div>
            <div className="truncate text-[10px] text-teal-300">{t('app.tagline')}</div>
          </div>
        </div>

        {renderNavGroups()}

        <div className="border-t border-white/10 p-3 space-y-2.5">
          <div className="flex items-center justify-between px-2">
            <div className="min-w-0">
              <div className="truncate text-xs font-medium text-white">
                {user?.full_name || user?.email}
              </div>
              <div className="truncate text-[10px] text-slate-400">{user?.email}</div>
            </div>
            <button
              type="button"
              onClick={logout}
              title={t('nav.logout')}
              className="rounded-lg p-1.5 text-slate-400 hover:bg-white/10 hover:text-white"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Mobile Slide-Over Drawer */}
      {drawerOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-slate-950/60 backdrop-blur-xs"
            onClick={() => setDrawerOpen(false)}
          />
          <aside className="relative flex w-72 max-w-[85vw] flex-col bg-navy-900 text-white shadow-2xl">
            <div className="flex items-center justify-between px-4 py-4 border-b border-white/10">
              <div className="flex items-center gap-2">
                <Activity className="h-5 w-5 text-teal-400" />
                <span className="font-bold">{t('app.name')}</span>
              </div>
              <button
                type="button"
                onClick={() => setDrawerOpen(false)}
                className="rounded-lg p-1.5 text-slate-300 hover:bg-white/10"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            {renderNavGroups()}
            <div className="border-t border-white/10 p-3 flex items-center justify-between">
              <span className="truncate text-xs text-slate-300">{user?.email}</span>
              <button
                type="button"
                onClick={logout}
                className="inline-flex items-center gap-1.5 rounded-lg bg-white/10 px-3 py-1.5 text-xs text-white"
              >
                <LogOut className="h-3.5 w-3.5" /> {t('nav.logout')}
              </button>
            </div>
          </aside>
        </div>
      )}

      {/* Main Column */}
      <div className="flex flex-1 flex-col lg:pl-64 min-w-0">
        {/* Top Header */}
        <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur-xs">
          <div className="flex h-14 items-center justify-between gap-3 px-4 sm:px-6">
            <div className="flex items-center gap-2.5 min-w-0">
              <button
                type="button"
                onClick={() => setDrawerOpen(true)}
                className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
                aria-label={t('nav.menu')}
              >
                <Menu className="h-5 w-5" />
              </button>
              <div className="flex items-center gap-2 lg:hidden">
                <Activity className="h-5 w-5 text-teal-600" />
                <span className="font-bold text-navy-900">{t('app.name')}</span>
              </div>
              <div className="hidden lg:flex items-center gap-2 text-xs text-slate-500">
                <span>{t('app.disclaimerShort')}</span>
              </div>
            </div>

            <div className="flex items-center gap-2.5">
              {/* Honest Sync Status Badge */}
              <div
                className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium ${
                  isOnline
                    ? 'border-emerald-200 bg-emerald-50 text-emerald-800'
                    : 'border-amber-300 bg-amber-50 text-amber-900'
                }`}
                title={isOnline ? t('sync.online') : t('sync.offline')}
              >
                {isOnline ? <Wifi className="h-3.5 w-3.5" /> : <WifiOff className="h-3.5 w-3.5" />}
                <span className="hidden sm:inline">
                  {isOnline ? t('sync.online') : t('sync.offline')}
                </span>
              </div>

              {/* Language Switcher */}
              <div className="inline-flex rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs font-semibold">
                <button
                  type="button"
                  onClick={() => handleToggleLanguage('en')}
                  className={`rounded-md px-2 py-1 transition-colors ${
                    currentLang === 'en' ? 'bg-navy-900 text-white' : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  EN
                </button>
                <button
                  type="button"
                  onClick={() => handleToggleLanguage('fr')}
                  className={`rounded-md px-2 py-1 transition-colors ${
                    currentLang === 'fr' ? 'bg-navy-900 text-white' : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  FR
                </button>
              </div>
            </div>
          </div>

          {!isOnline && (
            <div className="border-t border-amber-200 bg-amber-50 px-4 py-2 text-xs text-amber-900">
              {t('sync.offlineWriteBlocked')}
            </div>
          )}
        </header>

        {/* Page Content */}
        <main className="flex-1 px-4 py-5 sm:px-6 lg:px-8 pb-24 lg:pb-8 max-w-7xl w-full mx-auto">
          {children}
        </main>

        {/* Footer Medical Notice (desktop) */}
        <footer className="hidden lg:block border-t border-slate-200 bg-white px-8 py-3 text-[11px] text-slate-500">
          {t('app.disclaimerFull')}
        </footer>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav
        className="fixed bottom-0 inset-x-0 z-30 flex items-center justify-around border-t border-slate-200 bg-white px-2 py-1.5 shadow-lg lg:hidden"
        aria-label="Mobile navigation"
      >
        {MOBILE_BAR_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = activeSection === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => handleNavClick(item.id)}
              className={`relative flex flex-col items-center gap-0.5 rounded-lg px-2.5 py-1.5 text-[10px] font-medium min-w-[60px] ${
                isActive ? 'text-teal-700' : 'text-slate-500'
              }`}
            >
              <Icon className="h-5 w-5" />
              <span className="truncate max-w-[68px]">{t(item.labelKey)}</span>
              {item.id === 'alerts' && activeAlertCount > 0 && (
                <span className="absolute right-2 top-0.5 inline-flex h-4 min-w-4 items-center justify-center rounded-full bg-red-600 px-1 text-[9px] font-bold text-white">
                  {activeAlertCount}
                </span>
              )}
            </button>
          );
        })}
        <button
          type="button"
          onClick={() => setDrawerOpen(true)}
          className="flex flex-col items-center gap-0.5 rounded-lg px-2.5 py-1.5 text-[10px] font-medium text-slate-500 min-w-[60px]"
        >
          <Menu className="h-5 w-5" />
          <span>{t('nav.menu')}</span>
        </button>
      </nav>
    </div>
  );
};
