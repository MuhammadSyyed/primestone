import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import { DASHBOARD_PATH } from "../constants/site";

const AuthContext = createContext(null);
const TOKEN_KEY = "estate_token";

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY));
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!token);

  const refreshUser = useCallback(async (tok = token) => {
    if (!tok) {
      setUser(null);
      setLoading(false);
      return null;
    }
    try {
      const me = await api.get("/api/auth/me", tok);
      setUser(me);
      return me;
    } catch {
      localStorage.removeItem(TOKEN_KEY);
      setToken(null);
      setUser(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const login = async (email, password) => {
    const data = await api.login(email, password);
    localStorage.setItem(TOKEN_KEY, data.access_token);
    setToken(data.access_token);
    const me = await api.get("/api/auth/me", data.access_token);
    setUser(me);
    return me;
  };

  const register = async (payload) => {
    await api.post("/api/auth/register", payload);
    return login(payload.email, payload.password);
  };

  const logout = () => {
    localStorage.removeItem(TOKEN_KEY);
    setToken(null);
    setUser(null);
  };

  const value = useMemo(
    () => ({
      token,
      user,
      loading,
      login,
      register,
      logout,
      refreshUser,
      dashboardPath: user ? DASHBOARD_PATH[user.role] : "/login",
      isStaff: user && (user.role === "admin" || user.role === "agent"),
    }),
    [token, user, loading, refreshUser]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
