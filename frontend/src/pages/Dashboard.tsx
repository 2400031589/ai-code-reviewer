import { useEffect, useState } from "react";
import { fetchDashboardStats } from "../api/client";
import type { DashboardStats } from "../api/client";
import StatCard from "../components/StatCard";
import AccessPanel from "../components/AccessPanel";
import AuditPanel from "../components/AuditPanel";
import DeviceApprovals from "../components/DeviceApprovals";

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const loadStats = () => {
    setLoading(true);
    setError(null);
    fetchDashboardStats()
      .then(setStats)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadStats();
  }, []);

  return (
    <div className="space-y-8">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Dashboard</h1>
          <p className="text-sm text-slate-400">Overview of your code review activity</p>
        </div>
        <button
          onClick={loadStats}
          disabled={loading}
          className="rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 disabled:opacity-50"
        >
          {loading ? "Loading..." : "Refresh"}
        </button>
      </header>

      {error && (
        <div className="rounded-lg border border-red-800 bg-red-950 p-4 text-sm text-red-300">
          Could not load dashboard data: {error}. Make sure the backend is running on port 8000.
        </div>
      )}

      {stats && (
        <>
          <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
            <StatCard label="Files analyzed" value={stats.total_files_analyzed} />
            <StatCard label="Bugs detected" value={stats.total_bugs_detected} />
            <StatCard label="Critical issues" value={stats.critical_issues} accent="danger" />
            <StatCard label="Security issues" value={stats.security_issues} accent="warning" />
            <StatCard label="Successful tests" value={stats.successful_tests} accent="success" />
          </section>

          <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <h2 className="mb-4 text-lg font-medium">Recent code reviews</h2>
            {stats.recent_reviews.length === 0 ? (
              <p className="text-sm text-slate-400">
                No reviews yet. Reviews appear here after you run an analysis in the Code editor.
              </p>
            ) : (
              <ul className="divide-y divide-slate-800">
                {stats.recent_reviews.map((review) => (
                  <li key={review.id} className="flex items-center justify-between py-3">
                    <div>
                      <p className="font-medium">{review.title}</p>
                      <p className="text-xs text-slate-500">
                        {review.source_type} · {review.created_at}
                      </p>
                    </div>
                    <span className="text-sm text-slate-300">{review.bugs_found} bugs</span>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      )}
      <DeviceApprovals />
      <AccessPanel />
      <AuditPanel />
    </div>
  );
}