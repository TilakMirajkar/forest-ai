const TOKEN_KEY = "forest.token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

type UnauthorizedHandler = () => void;
let onUnauthorized: UnauthorizedHandler | null = null;

/** The auth layer registers a handler so an expired session can sign the user out. */
export function setUnauthorizedHandler(handler: UnauthorizedHandler | null) {
  onUnauthorized = handler;
}

/** Calls the backend through the Vite proxy at /api. */
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const isForm = init.body instanceof URLSearchParams;
  if (init.body && !isForm) headers.set("Content-Type", "application/json");

  const token = tokenStore.get();
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const res = await fetch(`/api${path}`, { ...init, headers });
  if (res.status === 204) return undefined as T;

  const data = await res.json().catch(() => null);

  // An expired or invalid token ends the session. Login failures (/auth/*) are
  // handled by the login form, so they are excluded here.
  if (res.status === 401 && !path.startsWith("/auth/")) {
    tokenStore.clear();
    onUnauthorized?.();
    throw new ApiError(401, "Your session ended. Please sign in again.");
  }

  if (!res.ok) {
    const detail = data?.detail;
    const message = typeof detail === "string" ? detail : "Something went wrong";
    throw new ApiError(res.status, message);
  }
  return data as T;
}