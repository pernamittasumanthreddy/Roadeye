import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, tokenStore } from "@/services/api";
import type { UserProfile } from "@/types";

interface AuthContextValue {
  user: UserProfile | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<UserProfile>;
  register: (payload: { email: string; full_name: string; phone?: string; password: string }) => Promise<UserProfile>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshProfile = useCallback(async () => {
    if (!tokenStore.getAccess()) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get<UserProfile>("/auth/me/");
      setUser(res.data);
    } catch {
      tokenStore.clear();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshProfile();
  }, [refreshProfile]);

  const login = async (email: string, password: string) => {
    const res = await api.post<{ access: string; refresh: string; user: UserProfile }>("/auth/login/", {
      email,
      password,
    });
    tokenStore.set(res.data.access, res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const register = async (payload: { email: string; full_name: string; phone?: string; password: string }) => {
    const res = await api.post<{ access: string; refresh: string; user: UserProfile }>("/auth/register/", payload);
    tokenStore.set(res.data.access, res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const logout = async () => {
    const refresh = tokenStore.getRefresh();
    try {
      if (refresh) await api.post("/auth/logout/", { refresh });
    } catch {
      // ignore network error on logout
    }
    tokenStore.clear();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshProfile }}>
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
