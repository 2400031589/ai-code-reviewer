import { useEffect, useState } from "react";
import { fetchAccess, type AccessSummary } from "../api/access";
import { blockDevice, unblockDevice } from "../api/devices";

export default function AccessPanel() {
  const [data, setData] = useState<AccessSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [busyIp, setBusyIp] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    setError(null);
    fetchAccess()
      .then(setData)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const blockedIps = new Set(data?.blocked.map((b) => b.client_ip) ?? []);

  async function toggleBlock(ip: string, device: string) {
    setBusyIp(ip);
    setError(null);
    try {
      if (blockedIps.has(ip)) {
        await unblockDevice(ip);
      } else {
        const reason = window.prompt(`Reason for blocking ${ip} (optional)`) ?? undefined;
        if (reason === undefined && !window.confirm(`Block ${device} at ${ip}?`)) return;
        await blockDevice(ip, device, reason || undefined);
      }
      load();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusyIp(null);
    }
  }

  return (
    <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900 p-5">
      <header className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-medium">Access activity</h2>
          <p className="text-xs text-slate-500">
            Devices that reached this app. Only allowlisted addresses can use it, and blocked devices are refused.
          </p>
        </div>
        <button
          onClick={load}
          disabled={loading}
          className="cursor-pointer rounded-lg border border-slate-700 px-3 py-1.5 text-sm hover:bg-slate-800 disabled:opacity-50"
        >
          {loading ? "Loading..." : "Refresh"}
        </button>
      </header>

      {error && (
        <div className="rounded-lg border border-red-800 bg-red-950 p-3 text-sm text-red-300">{error}</div>
      )}

      {data && (
        <>
          <p className="text-sm text-slate-400">
            Allowed addresses: <span className="text-slate-200">{data.allowed_ips.join(", ")}</span>
          </p>

          <div>
            <h3 className="mb-2 text-sm font-semibold text-slate-200">Devices</h3>
            {data.devices.length === 0 ? (
              <p className="text-sm text-slate-500">No activity recorded yet.</p>
            ) : (
              <table className="w-full text-left text-sm">
                <thead className="text-xs uppercase text-slate-500">
                  <tr>
                    <th className="py-2 pr-4">Device</th>
                    <th className="py-2 pr-4">Address</th>
                    <th className="py-2 pr-4">Requests</th>
                    <th className="py-2 pr-4">Blocked</th>
                    <th className="py-2 pr-4">Last seen</th>
                    <th className="py-2"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {data.devices.map((d) => {
                    const isBlocked = blockedIps.has(d.client_ip);
                    return (
                      <tr key={`${d.client_ip}-${d.device}`}>
                        <td className="py-2 pr-4 text-slate-100">{d.device}</td>
                        <td className="py-2 pr-4 text-slate-400">{d.client_ip}</td>
                        <td className="py-2 pr-4 text-slate-300">{d.requests}</td>
                        <td className={`py-2 pr-4 ${d.blocked > 0 ? "text-red-400" : "text-slate-300"}`}>
                          {d.blocked}
                        </td>
                        <td className="py-2 pr-4 text-slate-400">{d.last_seen}</td>
                        <td className="py-2 text-right">
                          <button
                            onClick={() => toggleBlock(d.client_ip, d.device)}
                            disabled={busyIp === d.client_ip}
                            className={`cursor-pointer rounded border px-2 py-1 text-xs disabled:opacity-50 ${
                              isBlocked
                                ? "border-emerald-800 text-emerald-300 hover:bg-emerald-950"
                                : "border-red-800 text-red-300 hover:bg-red-950"
                            }`}
                          >
                            {isBlocked ? "Unblock" : "Block"}
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>

          <div>
            <h3 className="mb-2 text-sm font-semibold text-slate-200">Blocked devices</h3>
            {data.blocked.length === 0 ? (
              <p className="text-sm text-slate-500">No devices are blocked.</p>
            ) : (
              <ul className="divide-y divide-slate-800 text-sm">
                {data.blocked.map((b) => (
                  <li key={b.client_ip} className="flex items-center justify-between py-2">
                    <div>
                      <span className="text-slate-100">{b.device}</span>{" "}
                      <span className="text-slate-500">{b.client_ip}</span>
                      {b.reason && <p className="text-xs text-slate-400">Reason: {b.reason}</p>}
                    </div>
                    <span className="text-xs text-slate-500">blocked {b.blocked_at}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div>
            <h3 className="mb-2 text-sm font-semibold text-slate-200">Recent requests</h3>
            {data.recent.length === 0 ? (
              <p className="text-sm text-slate-500">Nothing yet.</p>
            ) : (
              <ul className="divide-y divide-slate-800 text-sm">
                {data.recent.map((e, i) => (
                  <li key={i} className="flex flex-wrap items-center justify-between gap-2 py-2">
                    <div>
                      <span className="text-slate-200">{e.device}</span>{" "}
                      <span className="text-slate-500">
                        {e.client_ip} · {e.method} {e.path}
                      </span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span
                        className={`rounded border px-2 py-0.5 text-xs ${
                          e.allowed
                            ? "border-emerald-800 bg-emerald-950 text-emerald-300"
                            : "border-red-800 bg-red-950 text-red-300"
                        }`}
                      >
                        {e.allowed ? "Allowed" : "Blocked"}
                      </span>
                      <span className="text-xs text-slate-500">{e.created_at}</span>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </section>
  );
}