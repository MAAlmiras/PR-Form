/**
 * The web app talks only to its own origin (/api, /auth). State-changing calls carry the CSRF token the
 * session endpoint hands out; cookies are HttpOnly and never read by script.
 */
let csrf: string | null = null;

export interface SessionInfo {
  state: "signed_out" | "pending_device" | "active";
  /** Which sign-in adapter runs: Microsoft 365, or the stand-in until it is connected (D-108). */
  provider: "entra" | "dev";
  /** Mail is kept in the in-app outbox (staging stand-in) and read in the test mailbox. */
  mailOutbox: boolean;
}

export async function sessionInfo(): Promise<SessionInfo> {
  const r = await fetch("/auth/session", { credentials: "same-origin" });
  const body = (await r.json()) as SessionInfo & { csrfToken?: string };
  csrf = body.csrfToken ?? null;
  return { state: body.state, provider: body.provider, mailOutbox: body.mailOutbox };
}

export async function sessionState(): Promise<SessionInfo["state"]> {
  return (await sessionInfo()).state;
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
