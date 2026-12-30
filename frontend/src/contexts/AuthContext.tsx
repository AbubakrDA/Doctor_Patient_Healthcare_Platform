import { createContext, useContext, useEffect, useState } from "react";
import type { ReactNode } from "react";

interface AuthState {
  token: string | null;
  setToken: (t: string | null) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setTokenState] = useState<string | null>(() => localStorage.getItem("access_token"));
  const setToken = (t: string | null) => {
    if (t) localStorage.setItem("access_token", t);
    else localStorage.removeItem("access_token");
    setTokenState(t);
  };
  const logout = () => setToken(null);
  useEffect(() => {}, []);
  return <AuthContext.Provider value={{ token, setToken, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
