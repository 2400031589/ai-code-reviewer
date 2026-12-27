import { useEffect, useState } from "react";
import { fetchAuditEvent, fetchAuditList, type AuditEvent, type AuditListItem } from "../api/audit";

const ACTION_LABEL: Record<string, string> = {
  paste: "Pasted code",
  upload: "Uploaded files",
  upload_zip: "Uploaded ZIP",
  save: "Saved change",
  analyze: "Ran analysis",
};

function diffLineClass(line: string): string {
  if (line.startsWith("+++") || line.startsWith("---")) return "text-slate-400";
  if (line.startsWith("+")) return "bg-emerald-950/40 text-emerald-300";
  if (line.startsWith("-")) return "bg-red-950/40 text-red-300";
  if (line.startsWith("@@")) return "text-sky-300";
  return "text-slate-400";
}

export default function AuditPanel() {
  const [items, setItems] = useState<AuditListItem[]>([]);
  const [selected, setSelected] = useState<AuditEvent | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const load = () => {
    setLoading(true);
    setError(null);
    fetchAuditList(50)
      .then(setItems)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const open = (id: number) => {
    setError(null);
    fetchAuditEvent(id)
      .then(setSelected)
      .catch((err: Error) => setError(err.message));
  };

  const commands = (selected?.detail.commands as string[] | undefined) ?? [];

  return (
    <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900 p-5">
      <header className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-medium">Audit log</h2>
          <p className="text-xs text-slate-500">
            Who changed what, and which code was analyzed. Click View to see the details.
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

      {items.length === 0 ? (
        <p className="text-sm text-slate-500">No events yet. Paste, upload, save, or analyze code to see them here.</p>
      ) : (
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase text-slate-500">
            <tr>
              <th className="py-2 pr-4">Time</th>
              <th className="py-2 pr-4">Device</th>
              <th className="py-2 pr-4">Address</th>
              <th className="py-2 pr-4">Action</th>
              <th className="py-2 pr-4">Details</th>
              <th className="py-2"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {items.map((item) => (
              <tr key={item.id} className={selected?.id === item.id ? "bg-slate-800/40" : ""}>
                <td className="py-2 pr-4 whitespace-nowrap text-slate-400">{item.created_at}</td>
                <td className="py-2 pr-4 text-slate-100">{item.device}</td>
                <td className="py-2 pr-4 text-slate-400">{item.client_ip}</td>
                <td className="py-2 pr-4 text-slate-200">{ACTION_LABEL[item.action] ?? item.action}</td>
                <td className="py-2 pr-4 text-slate-300">
                  {item.summary}
                  {item.path && <span className="ml-2 text-xs text-slate-500">{item.path}</span>}
                </td>
                <td className="py-2 text-right">
                  <button
                    onClick={() => open(item.id)}
                    className="cursor-pointer rounded border border-slate-700 px-2 py-1 text-xs hover:bg-slate-800"
                  >
                    View
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {selected && (
        <div className="space-y-4 rounded-lg border border-slate-800 bg-slate-950 p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <p className="font-medium text-slate-100">
                {ACTION_LABEL[selected.action] ?? selected.action}
                {selected.path && <span className="ml-2 text-sm text-slate-400">{selected.path}</span>}
              </p>
              <p className="text-xs text-slate-500">
                {selected.created_at} · {selected.device} · {selected.client_ip}
                {selected.workspace_id && <> · workspace {selected.workspace_id.slice(0, 8)}</>}
              </p>
            </div>
            <button
              onClick={() => setSelected(null)}
              className="cursor-pointer rounded border border-slate-700 px-2 py-1 text-xs hover:bg-slate-800"
            >
              Close
            </button>
          </div>

          {selected.action === "analyze" && commands.length > 0 && (
            <div>
              <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">Commands run</p>
              <ul className="space-y-1">
                {commands.map((cmd, i) => (
                  <li key={i}>
                    <code className="text-xs text-slate-300">{cmd}</code>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {selected.action === "analyze" && selected.snapshot && (
            <div>
              <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">
                Code that was analyzed
              </p>
              <div className="space-y-2">
                {Object.entries(selected.snapshot).map(([path, text]) => (
                  <details key={path} className="rounded border border-slate-800 bg-slate-900 p-2">
                    <summary className="cursor-pointer text-sm text-slate-200">
                      {path}
                      <span className="ml-2 text-xs text-slate-500">
                        hash {(selected.detail.file_hashes as Record<string, string> | undefined)?.[path] ?? "n/a"}
                      </span>
                    </summary>
                    <pre className="mt-2 max-h-72 overflow-auto font-mono text-xs text-slate-300">{text}</pre>
                  </details>
                ))}
              </div>
            </div>
          )}

          {selected.action !== "analyze" && (
            <div>
              <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">Changes</p>
              {selected.diff ? (
                <pre className="max-h-96 overflow-auto rounded bg-slate-900 p-3 font-mono text-xs">
                  {selected.diff.split("\n").map((line, i) => (
                    <div key={i} className={`whitespace-pre px-1 ${diffLineClass(line)}`}>
                      {line || " "}
                    </div>
                  ))}
                </pre>
              ) : (
                <p className="text-sm text-slate-400">
                  {selected.detail && Object.keys(selected.detail).length > 0
                    ? JSON.stringify(selected.detail, null, 2)
                    : "No content change recorded."}
                </p>
              )}
            </div>
          )}
        </div>
      )}
    </section>
  );
}