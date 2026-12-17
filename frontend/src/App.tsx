import React, { useState } from 'react';
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import { AuthProvider, useAuth } from './hooks/useAuth';
import { AppLayout, type NavSection } from './layouts/AppLayout';
import { AuthPage } from './pages/AuthPage';
import { OverviewPage } from './pages/OverviewPage';
import { ProfilePage } from './pages/ProfilePage';
import { MeasurementsPage } from './pages/MeasurementsPage';
import { BodyCompositionPage } from './pages/BodyCompositionPage';
import { LabsPage } from './pages/LabsPage';
import { ClinicalPage } from './pages/ClinicalPage';
import { CardiovascularPage } from './pages/CardiovascularPage';
import { IndicatorsPage } from './pages/IndicatorsPage';
import { RiskAssessmentPage } from './pages/RiskAssessmentPage';
import { AlertsPage } from './pages/AlertsPage';
import { OptimizationPage } from './pages/OptimizationPage';
import { ProgressPage } from './pages/ProgressPage';
import { ReferencesPage } from './pages/ReferencesPage';
import { DataManagementPage } from './pages/DataManagementPage';
import { SettingsPage } from './pages/SettingsPage';
import { apiRequest } from './services/api';
import type { AlertRecord } from './types/api';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

const AuthenticatedShell: React.FC = () => {
  const { user, loading } = useAuth();
  const [section, setSection] = useState<NavSection>('overview');

  const activeAlertsQ = useQuery({
    queryKey: ['alerts-active'],
    queryFn: () => apiRequest<AlertRecord[]>('/alerts/active'),
    enabled: Boolean(user),
  });

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-500">
        Loading PhysioTrack...
      </div>
    );
  }

  if (!user) {
    return <AuthPage />;
  }

  const renderSection = () => {
    switch (section) {
      case 'overview':
        return <OverviewPage onNavigate={setSection} />;
      case 'profile':
        return <ProfilePage />;
      case 'measurements':
        return <MeasurementsPage />;
      case 'bodyComposition':
        return <BodyCompositionPage />;
      case 'labs':
        return <LabsPage />;
      case 'clinical':
        return <ClinicalPage />;
      case 'cardiovascular':
        return <CardiovascularPage />;
      case 'indicators':
        return <IndicatorsPage />;
      case 'riskAssessment':
        return <RiskAssessmentPage />;
      case 'alerts':
        return <AlertsPage />;
      case 'optimization':
        return <OptimizationPage />;
      case 'progress':
        return <ProgressPage />;
      case 'references':
        return <ReferencesPage />;
      case 'dataManagement':
        return <DataManagementPage />;
      case 'settings':
        return <SettingsPage />;
    }
  };

  return (
    <AppLayout
      activeSection={section}
      onSelectSection={setSection}
      activeAlertCount={activeAlertsQ.data?.length || 0}
    >
      {renderSection()}
    </AppLayout>
  );
};

export const App: React.FC = () => (
  <QueryClientProvider client={queryClient}>
    <AuthProvider>
      <AuthenticatedShell />
    </AuthProvider>
  </QueryClientProvider>
);

export default App;
