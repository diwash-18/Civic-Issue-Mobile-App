import React, { createContext, useContext, useEffect, useMemo, useState } from 'react';

import { authService } from '../api/authService';
import { AuthTokens, User } from '../types/auth';
import { clearSession, getSession, saveSession } from './tokenStorage';

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (fullName: string, email: string, phone: string | null, password: string) => Promise<void>;
  logout: () => Promise<void>;
  updateUser: (user: User) => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getSession().then(async ({ userJson }) => {
      if (userJson) {
        try {
          setUser(JSON.parse(userJson) as User);
        } catch {
          await clearSession();
        }
      }
      setIsLoading(false);
    });
  }, []);

  const persist = async (tokens: AuthTokens) => {
    await saveSession(tokens.access_token, tokens.refresh_token, JSON.stringify(tokens.user));
    setUser(tokens.user);
  };

  const value = useMemo<AuthContextValue>(() => ({
    user,
    isLoading,
    login: async (email, password) => persist(await authService.login(email, password)),
    register: async (fullName, email, phone, password) => persist(await authService.register(fullName, email, phone, password)),
    logout: async () => {
      const { refreshToken } = await getSession();
      if (refreshToken) await authService.logout(refreshToken).catch(() => undefined);
      await clearSession();
      setUser(null);
    },
    updateUser: async (nextUser) => {
      const { accessToken, refreshToken } = await getSession();
      if (accessToken && refreshToken) {
        await saveSession(accessToken, refreshToken, JSON.stringify(nextUser));
      }
      setUser(nextUser);
    },
  }), [user, isLoading]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth must be used inside AuthProvider');
  return value;
}
