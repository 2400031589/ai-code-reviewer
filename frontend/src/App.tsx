import { useEffect, useState } from "react";
import { fetchHealth } from "./api/client";
import Dashboard from "./pages/Dashboard";

function BackendStatus() {
  const [online, setOnline] = useState<boolean | null>(null);

  useEffect(() => {
    fetchHealth()
      .then(() => setOnline(true))
      .catch(() => setOnline(false));
  }, []);

  const color =
    online === null ? "bg-slate-500" : online ? "bg-emerald-500" : "bg-red-500";
  const label =
    online === null ? "Checking..." : online ? "Backend online" : "Backend offline";

  return (
    <div className="flex items-center gap-2 text-sm text-slate-400">
      <span className={`h-2.5 w-2.5 rounded-full ${color}`} />
      {label}
    </div>
  );
}

export default function App() {
  return (
    <div className="flex min-h-screen">
      <aside className="flex w-60 flex-col justify-between border-r border-slate-800 bg-slate-900 p-5">
        <div>
          <h2 className="text-lg font-semibold">AI Code Reviewer</h2>
          <p className="mt-1 text-xs text-slate-500">Local · Private · Personal</p>
        </div>
        <BackendStatus />
      </aside>

      <main className="flex-1 p-8">
        <Dashboard />
      </main>
    </div>
  );
}