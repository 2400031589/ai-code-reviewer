export interface AccessDevice {
  client_ip: string;
  device: string;
  requests: number;
  blocked: number;
  last_seen: string;
}

export interface AccessEntry {
  created_at: string;
  client_ip: string;
  device: string;
  method: string;
  path: string;
  allowed: boolean;
}

export interface BlockedEntry {
  client_ip: string;
  device: string;
  reason: string | null;
  blocked_at: string;
}

export interface AccessSummary {
  allowed_ips: string[];
  devices: AccessDevice[];
  recent: AccessEntry[];
  blocked: BlockedEntry[];
}

export async function fetchAccess(limit = 20): Promise<AccessSummary> {
  const response = await fetch(`/api/access?limit=${limit}`);
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as { detail?: string };
    throw new Error(body.detail ?? `Access log failed with status ${response.status}`);
  }
  return (await response.json()) as AccessSummary;
}