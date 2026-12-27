import { useEffect, useState } from "react";
import { approveDevice, fetchDevices, revokeDevice, type DeviceRow } from "../api/auth";

export default function DeviceApprovals() {
  const [devices, setDevices] = useState<DeviceRow[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = () => {
    setError(null);
    fetchDevices()
      .then(setDevices)
      .catch((err: Error) => setError(err.message));
  };

  useEffect(() => {
    load();
  }, []);

  async function act(device: DeviceRow) {
    setBusyId(device.device_id);
    setError(null);
    try {
      if (device.status === "approved") {
        if (!window.confirm(`Revoke access for ${device.label} (${device.client_ip})?`)) return;
        await revokeDevice(device.device_id);
      } else {
        await approveDevice(device.device_id);
      }
      load();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusyId(null);
    }
  }

  const pendingCount = devices.filter((d) => d.status === "pending").length;

  return (
    <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900 p-5">
      <header className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-medium">Device access</h2>
          <p className="text-xs text-slate-500">
            Only approved devices can reach the site. {pendingCount > 0 && `${pendingCount} waiting for approval.`}
          </p>
        </div>
        <button
          onClick={load}
          className="cursor-pointer rounded-lg border border-slate-700 px-3 py-1.5 text-sm hover:bg-slate-800"
        >
          Refresh
        </button>
      </header>

      {error && <div className="rounded-lg border border-red-800 bg-red-950 p-3 text-sm text-red-300">{error}</div>}

      {devices.length === 0 ? (
        <p className="text-sm text-slate-500">No devices have connected yet.</p>
      ) : (
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase text-slate-500">
            <tr>
              <th className="py-2 pr-4">Device</th>
              <th className="py-2 pr-4">Address</th>
              <th className="py-2 pr-4">Status</th>
              <th className="py-2 pr-4">Last seen</th>
              <th className="py-2"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {devices.map((d) => (
              <tr key={d.device_id}>
                <td className="py-2 pr-4">
                  <span className="text-slate-100">{d.label}</span>
                  <p className="font-mono text-xs text-slate-500">{d.device_id.slice(0, 12)}…</p>
                </td>
                <td className="py-2 pr-4 text-slate-400">{d.client_ip}</td>
                <td className="py-2 pr-4">
                  <span
                    className={
                      d.status === "approved"
                        ? "text-emerald-300"
                        : d.status === "pending"
                          ? "text-amber-300"
                          : "text-red-300"
                    }
                  >
                    {d.status}
                  </span>
                </td>
                <td className="py-2 pr-4 text-slate-400">{d.last_seen}</td>
                <td className="py-2 text-right">
                  <button
                    onClick={() => act(d)}
                    disabled={busyId === d.device_id}
                    className={`cursor-pointer rounded border px-2 py-1 text-xs disabled:opacity-50 ${
                      d.status === "approved"
                        ? "border-red-800 text-red-300 hover:bg-red-950"
                        : "border-emerald-800 text-emerald-300 hover:bg-emerald-950"
                    }`}
                  >
                    {d.status === "approved" ? "Revoke" : "Approve"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}