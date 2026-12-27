export interface BlockedDevice {
  client_ip: string;
  device: string;
  reason: string | null;
  blocked_at: string;
}

async function parse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as { detail?: string };
    throw new Error(body.detail ?? `Request failed with status ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function blockDevice(client_ip: string, device: string, reason?: string): Promise<void> {
  await parse<unknown>(
    await fetch("/api/devices/block", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ client_ip, device, reason: reason ?? null }),
    })
  );
}

export async function unblockDevice(client_ip: string): Promise<void> {
  await parse<unknown>(await fetch(`/api/devices/block/${encodeURIComponent(client_ip)}`, { method: "DELETE" }));
}