import { useState, type FormEvent, type ReactNode } from "react";
import { login, type AuthStatus } from "../api/auth";

interface LoginPageProps {
  status: AuthStatus;
  onChanged: () => void;
}

const CARD = "w-full max-w-md space-y-4 rounded-xl border border-slate-800 bg-slate-900 p-6";
const INPUT = "w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm";
const BUTTON = "cursor-pointer rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white hover:bg-sky-500 disabled:opacity-50";

function Shell({ children }: { children: ReactNode }) {
  return <div className="flex min-h-screen items-center justify-center p-6">{children}</div>;
}

export default function LoginPage({ status, onChanged }: LoginPageProps) {
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(password);
      setPassword("");
      onChanged();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  if (status.needs_setup) {
    return (
      <Shell>
        <div className={CARD}>
          <h1 className="text-lg font-semibold">Setup needed</h1>
          <p className="text-sm text-slate-400">
            The owner password has not been set yet. On the computer that runs the backend, open a terminal in the
            backend folder and run:
          </p>
          <pre className="rounded bg-slate-950 p-3 text-sm text-slate-200">python -m app.cli set-password</pre>
          <button onClick={onChanged} className={BUTTON}>
            Check again
          </button>
        </div>
      </Shell>
    );
  }

  if (status.device_status !== "approved") {
    const revoked = status.device_status === "revoked";
    return (
      <Shell>
        <div className={CARD}>
          <h1 className="text-lg font-semibold">
            {revoked ? "This device was revoked" : "Waiting for owner approval"}
          </h1>
          <p className="text-sm text-slate-400">
            {revoked
              ? "The owner removed access for this device."
              : "This device must be approved by the owner before you can sign in. Send the owner this device ID:"}
          </p>
          {!revoked && (
            <pre className="break-all rounded bg-slate-950 p-3 text-xs text-slate-200">{status.device_id}</pre>
          )}
          <button onClick={onChanged} className={BUTTON}>
            Check again
          </button>
        </div>
      </Shell>
    );
  }

  return (
    <Shell>
      <form onSubmit={submit} className={CARD}>
        <h1 className="text-lg font-semibold">Owner sign in</h1>
        <input
          type="password"
          autoFocus
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password"
          className={INPUT}
        />
        {error && <p className="rounded border border-red-800 bg-red-950 p-2 text-sm text-red-300">{error}</p>}
        <button type="submit" disabled={busy || !password} className={BUTTON}>
          {busy ? "Signing in..." : "Sign in"}
        </button>
      </form>
    </Shell>
  );
}