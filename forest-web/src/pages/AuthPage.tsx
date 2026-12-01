import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { ApiError } from "../api/client";

export default function AuthPage() {
  const { authed, login, register } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (authed) return <Navigate to="/write" replace />;

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      if (mode === "login") await login(email, password);
      else await register(email, password);
      navigate("/write", { replace: true });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not connect");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-dvh flex-col justify-center px-6">
      <div className="mx-auto w-full max-w-sm">
        <p className="text-center font-serif text-4xl italic text-forest">Forest</p>
        <p className="mt-2 text-center text-sm opacity-60">
          Write a little each day. Watch something grow.
        </p>

        <form onSubmit={submit} className="mt-10 space-y-4">
          <input
            type="email" required placeholder="Email" value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded-2xl border border-gold/40 bg-white/70 px-4 py-3 outline-none focus:border-forest"
          />
          <input
            type="password" required minLength={8} placeholder="Password" value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded-2xl border border-gold/40 bg-white/70 px-4 py-3 outline-none focus:border-forest"
          />
          {error && <p className="text-sm text-red-700">{error}</p>}
          <button
            disabled={busy}
            className="w-full rounded-full bg-forest py-3 font-medium text-parchment disabled:opacity-50"
          >
            {mode === "login" ? "Sign in" : "Create account"}
          </button>
        </form>

        <button
          onClick={() => setMode(mode === "login" ? "register" : "login")}
          className="mt-6 w-full text-center text-sm text-forest underline-offset-4 hover:underline"
        >
          {mode === "login" ? "New here? Create an account" : "Already have an account? Sign in"}
        </button>
      </div>
    </div>
  );
}