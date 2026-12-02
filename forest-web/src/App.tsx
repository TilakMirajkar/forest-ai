import { Navigate, Outlet, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth/useAuth";
import { BottomNav } from "./components/BottomNav";
import AuthPage from "./pages/AuthPage";
import Entries from "./pages/Entries";
import Garden from "./pages/Garden";
import Week from "./pages/Week";
import Write from "./pages/Write";

function RequireAuth() {
  const { authed } = useAuth();
  if (!authed) return <Navigate to="/login" replace />;
  return <Outlet />;
}

function AppShell() {
  const { logout } = useAuth();
  return (
    <div className="mx-auto min-h-dvh max-w-md px-5 pb-28 pt-8">
      <header className="mb-4 flex justify-end">
        <button
          onClick={logout}
          className="text-sm text-forest opacity-70 transition hover:opacity-100"
        >
          Log out
        </button>
      </header>
      <Outlet />
      <BottomNav />
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<AuthPage />} />
      <Route element={<RequireAuth />}>
        <Route element={<AppShell />}>
          <Route path="/write" element={<Write />} />
          <Route path="/entries" element={<Entries />} />
          <Route path="/week" element={<Week />} />
          <Route path="/garden" element={<Garden />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/write" replace />} />
    </Routes>
  );
}