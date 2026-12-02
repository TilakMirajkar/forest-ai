import { useEffect, useState, type ReactNode } from "react";
import { api, setUnauthorizedHandler, tokenStore } from "../api/client";
import { AuthContext, type AuthState } from "./context";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [authed, setAuthed] = useState(() => !!tokenStore.get());

  // When any request gets a 401, mark the user signed out.
  useEffect(() => {
    setUnauthorizedHandler(() => setAuthed(false));
    return () => setUnauthorizedHandler(null);
  }, []);

  const login = async (email: string, password: string) => {
    const body = new URLSearchParams({ username: email, password });
    const { access_token } = await api<{ access_token: string }>("/auth/token", {
      method: "POST",
      body,
    });
    tokenStore.set(access_token);
    setAuthed(true);
  };

  const register = async (email: string, password: string) => {
    await api("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    await login(email, password);
  };

  const logout = () => {
    tokenStore.clear();
    setAuthed(false);
  };

  const value: AuthState = { authed, login, register, logout };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}