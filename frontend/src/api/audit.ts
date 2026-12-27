export interface AuditListItem {
  id: number;
  created_at: string;
  client_ip: string;
  device: string;
  action: string;
  workspace_id: string | null;
  path: string | null;
  summary: string;
}

export interface AuditEvent extends AuditListItem {
  before_text: string | null;
  after_text: string | null;
  detail: Record<string, unknown>;
  snapshot: Record<string, string> | null;
  diff: string;
}

async function parse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as { detail?: string };
    throw new Error(body.detail ?? `Request failed with status ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function fetchAuditList(limit = 50): Promise<AuditListItem[]> {
  return parse<AuditListItem[]>(await fetch(`/api/audit?limit=${limit}`));
}

export async function fetchAuditEvent(id: number): Promise<AuditEvent> {
  return parse<AuditEvent>(await fetch(`/api/audit/${id}`));
}