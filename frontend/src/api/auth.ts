export interface AuthStatus {
  needs_setup: boolean;
  device_id: string;
  device_status: "pending" | "approved" | "revoked";
  logged_in: boolean;
  require_login: boolean;
}

export interface DeviceRow {
  device_id: string;
  status: "pending" | "approved" | "revoked";
  label: string;
  client_ip: string;
  user_agent: string;
  first_seen: string;
  last_seen: string;
}

async function call<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as { detail?: string };
    throw new Error(body.detail ?? `Request failed with status ${response.status}`);
  }
  return (await response.json()) as T;
}

const JSON_HEADERS = { "Content-Type": "application/json" };

export const fetchStatus = () => call<AuthStatus>("/api/auth/status");

export const login = (password: string) =>
  call<{ ok: boolean }>("/api/auth/login", {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify({ password }),
  });

export const logout = () => call<{ ok: boolean }>("/api/auth/logout", { method: "POST" });

export const fetchDevices = () => call<DeviceRow[]>("/api/auth/devices");

export const approveDevice = (id: string) =>
  call<{ ok: boolean }>(`/api/auth/devices/${encodeURIComponent(id)}/approve`, { method: "POST" });

export const revokeDevice = (id: string) =>
  call<{ ok: boolean }>(`/api/auth/devices/${encodeURIComponent(id)}/revoke`, { method: "POST" });