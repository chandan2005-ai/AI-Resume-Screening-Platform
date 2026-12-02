import { createContext, useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import type { User, UserRole } from '../types';
import { authService, type LoginPayload, type RegisterPayload } from '../services/authService';

interface RegistrationResult {
  user: User;
  requiresApproval: boolean;
}

export interface AuthContextValue {
  user: User | null;
  token: string | null;
  loading: boolean;
  login: (payload: LoginPayload) => Promise<User>;
  register: (payload: RegisterPayload) => Promise<RegistrationResult>;
  updateUser: (user: User) => void;
  logout: () => void;
  hasRole: (...roles: UserRole[]) => boolean;
}

export const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function readCachedUser(): User | null {
  try {
    const saved = localStorage.getItem('tm_user');
    return saved ? JSON.parse(saved) as User : null;
  } catch {
    localStorage.removeItem('tm_user');
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('tm_access_token'));
  const [user, setUser] = useState<User | null>(() => (localStorage.getItem('tm_access_token') ? readCachedUser() : null));
  const [loading, setLoading] = useState(() => Boolean(localStorage.getItem('tm_access_token')));

  const clearSession = useCallback(() => {
    setUser(null);
    setToken(null);
    localStorage.removeItem('tm_access_token');
    localStorage.removeItem('tm_user');
  }, []);

  useEffect(() => {
    let cancelled = false;
    if (!token) {
      setUser(null);
      setLoading(false);
      localStorage.removeItem('tm_user');
      return () => { cancelled = true; };
    }

    setLoading(true);
    authService.me()
      .then((current) => {
        if (!cancelled) setUser(current);
      })
      .catch(() => {
        if (!cancelled) clearSession();
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => { cancelled = true; };
  }, [token, clearSession]);

  useEffect(() => {
    if (user) localStorage.setItem('tm_user', JSON.stringify(user));
    else localStorage.removeItem('tm_user');
  }, [user]);

  const login = useCallback(async (payload: LoginPayload) => {
    setLoading(true);
    try {
      const result = await authService.login(payload);
      localStorage.setItem('tm_access_token', result.access_token);
      setToken(result.access_token);
      setUser(result.user);
      return result.user;
    } finally {
      setLoading(false);
    }
  }, []);

  const register = useCallback(async (payload: RegisterPayload): Promise<RegistrationResult> => {
    setLoading(true);
    try {
      const result = await authService.register(payload);
      const requiresApproval = Boolean(result.approval_required || !result.access_token || result.user.status === 'pending');
      if (requiresApproval) {
        clearSession();
        return { user: result.user, requiresApproval: true };
      }
      localStorage.setItem('tm_access_token', result.access_token!);
      setToken(result.access_token!);
      setUser(result.user);
      return { user: result.user, requiresApproval: false };
    } finally {
      setLoading(false);
    }
  }, [clearSession]);

  const updateUser = useCallback((updated: User) => setUser(updated), []);
  const logout = clearSession;

  const value = useMemo<AuthContextValue>(() => ({
    user,
    token,
    loading,
    login,
    register,
    updateUser,
    logout,
    hasRole: (...roles) => Boolean(user && roles.includes(user.role)),
  }), [user, token, loading, login, register, updateUser, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
