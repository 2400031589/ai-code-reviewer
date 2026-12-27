import { useEffect, useState } from "react";
import { fetchHealth } from "./api/client";
import { fetchStatus, logout, type AuthStatus } from "./api/auth";
import Dashboard from "./pages/Dashboard";
import EditorPage from "./pages/EditorPage";
import LoginPage from "./pages/LoginPage";

type Page = "dashboard" | "editor";

const PAGE_LABELS: Record<Page, string> = {
  dashboard: "Dashboard",
  editor: "Code editor",
};

function BackendStatus() {
  const [online, setOnline] = useState<boolean | null>(null);

  useEffect(() => {
    fetchHealth()
      .then(() => setOnline(true))
      .catch(() => setOnline(false));
  }, []);

  const color = online === null ? "bg-slate-500" : online ? "bg-emerald-500" : "bg-red-500";
  const label = online === null ? "Checking..." : online ? "Backend online" : "Backend offline";

  return (
    <div className="flex items-center gap-2 text-sm text-slate-400">
      <span className={`h-2.5 w-2.5 rounded-full ${color}`} />
      {label}
    </div>
  );
}

export default function App() {
  const [auth, setAuth] = useState<AuthStatus | null>(null);
  const [authError, setAuthError] = useState<string | null>(null);
  const [page, setPage] = useState<Page>("dashboard");

  const refresh = () => {
    setAuthError(null);
    fetchStatus()
      .then(setAuth)
      .catch((err: Error) => setAuthError(err.message));
  };

  useEffect(() => {
    refresh();
  }, []);

  if (authError) {
    return (
      <div className="p-8 text-red-300">
        Cannot reach the backend: {authError}. Make sure it is running on port 8000.
      </div>
    );
  }
  if (!auth) {
    return <div className="p-8 text-slate-400">Checking access...</div>;
  }

  const unlocked = !auth.require_login || auth.logged_in;
  if (!unlocked) {
    return <LoginPage status={auth} onChanged={refresh} />;
  }

  async function handleLogout() {
    await logout().catch(() => undefined);
    refresh();
  }

  return (
    <div className="flex min-h-screen">
      <aside className="flex w-60 shrink-0 flex-col justify-between border-r border-slate-800 bg-slate-900 p-5">
        <div>
          <h2 className="text-lg font-semibold">AI Code Reviewer</h2>
          <p className="mt-1 text-xs text-slate-500">Local · Private · Personal</p>

          <nav className="mt-6 space-y-1">
            {(Object.keys(PAGE_LABELS) as Page[]).map((p) => (
              <button
                key={p}
                onClick={() => setPage(p)}
                className={`block w-full rounded-lg px-3 py-2 text-left text-sm ${
                  page === p ? "bg-slate-800 text-white" : "text-slate-400 hover:bg-slate-800/60"
                }`}
              >
                {PAGE_LABELS[p]}
              </button>
            ))}
          </nav>
        </div>

        <div className="space-y-3">
          {auth.require_login && (
            <button
              onClick={handleLogout}
              className="w-full cursor-pointer rounded-lg border border-slate-700 px-3 py-2 text-left text-sm text-slate-300 hover:bg-slate-800"
            >
              Sign out
            </button>
          )}
          <BackendStatus />
        </div>
      </aside>

      <main className="min-w-0 flex-1 p-8">
        {page === "dashboard" ? <Dashboard /> : <EditorPage />}
      </main>
    </div>
  );
}