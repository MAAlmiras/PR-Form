/**
 * The web app talks only to its own origin (/api, /auth). State-changing calls carry the CSRF token the
 * session endpoint hands out; cookies are HttpOnly and never read by script.
 */
let csrf: string | null = null;

export async function sessionState(): Promise<"signed_out" | "pending_device" | "active"> {
  const r = await fetch("/auth/session", { credentials: "same-origin" });
  const body = (await r.json()) as { state: "signed_out" | "pending_device" | "active"; csrfToken?: string };
  csrf = body.csrfToken ?? null;
  return body.state;
}

export async function getJson<T>(path: string): Promise<T> {
  const r = await fetch(path, { credentials: "same-origin" });
  if (!r.ok) throw Object.assign(new Error(`GET ${path} ${r.status}`), { status: r.status });
  return (await r.json()) as T;
}

export async function postJson<T>(path: string, body: unknown = {}): Promise<{ status: number; body: T }> {
  if (!csrf) await sessionState();
  const r = await fetch(path, {
    method: "POST",
    credentials: "same-origin",
    headers: { "content-type": "application/json", ...(csrf ? { "x-csrf-token": csrf } : {}) },
    body: JSON.stringify(body),
  });
  return { status: r.status, body: (await r.json().catch(() => ({}))) as T };
}
