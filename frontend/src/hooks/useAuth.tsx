import React, { createContext, useContext, useEffect, useState } from 'react';
import { apiRequest, getStoredToken, setStoredToken } from '../services/api';
import { setAppLanguage } from '../i18n';
import type { User, UserSettings } from '../types/api';

interface AuthContextValue {
  user: User | null;
  settings: UserSettings | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName: string, language: 'en' | 'fr') => Promise<void>;
  logout: () => Promise<void>;
  refreshSettings: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [loading, setLoading] = useState(true);

  const loadSession = async () => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const me = await apiRequest<User>('/users/me');
      setUser(me);
      const s = await apiRequest<UserSettings>('/users/me/settings');
      setSettings(s);
      if (s.language === 'en' || s.language === 'fr') {
        setAppLanguage(s.language);
      }
    } catch {
      setStoredToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSession();
  }, []);

  const login = async (email: string, password: string) => {
    const res = await apiRequest<{ access_token: string; user: User }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    setStoredToken(res.access_token);
    setUser(res.user);
    const s = await apiRequest<UserSettings>('/users/me/settings');
    setSettings(s);
    if (s.language === 'en' || s.language === 'fr') setAppLanguage(s.language);
  };

  const register = async (email: string, password: string, fullName: string, language: 'en' | 'fr') => {
    const res = await apiRequest<{ access_token: string; user: User }>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        email,
        password,
        full_name: fullName || null,
        language,
        gdpr_consent: true,
      }),
    });
    setStoredToken(res.access_token);
    setUser(res.user);
    const s = await apiRequest<UserSettings>('/users/me/settings');
    setSettings(s);
    setAppLanguage(language);
  };

  const logout = async () => {
    try {
      await apiRequest('/auth/logout', { method: 'POST' });
    } catch {
      // ignore if offline
    }
    setStoredToken(null);
    setUser(null);
    setSettings(null);
  };

  const refreshSettings = async () => {
    if (!user) return;
    const s = await apiRequest<UserSettings>('/users/me/settings');
    setSettings(s);
  };

  return (
    <AuthContext.Provider value={{ user, settings, loading, login, register, logout, refreshSettings }}>
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
