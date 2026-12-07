/**
 * Server-side sessions and trusted devices (SEC-09, A-05).
 * Cookie values are 256-bit random tokens; the database holds only their SHA-256 (sessions) or an HMAC with
 * DEVICE_SECRETS (devices). Idle timeout 8 hours, absolute limit 12 hours, trusted device 30 days.
 */
import type { Kysely } from "kysely";
import { hmac, randomToken, sha256 } from "../../shared/crypto.js";
import type { PlatformDb } from "../../shared/db.js";

export const SESSION_RULES = { idleHours: 8, absoluteHours: 12, pendingMinutes: 15, deviceDays: 30, touchSeconds: 60 } as const;
export const SESSION_COOKIE = "__Host-almiras-sid";
export const DEVICE_COOKIE = "__Host-almiras-dev";
export const OIDC_COOKIE = "__Host-almiras-oidc";

const H = 3600_000;

export interface SessionInfo {
  idHash: Buffer;
  userId: string;
  state: "pending_device" | "active";
  amr: string[];
}

export async function createSession(
  db: Kysely<PlatformDb>,
  p: { userId: string; state: "pending_device" | "active"; amr: string[]; ip: string | null; userAgent: string | null; now: Date },
): Promise<string> {
  const token = randomToken(32);
  await db
    .insertInto("session")
    .values({
      id_hash: sha256(token),
      user_id: p.userId,
      state: p.state,
      created_at: p.now,
      last_seen_at: p.now,
      // A session waiting for the device code lives 15 minutes only (B1A-SEC-08).
      absolute_expires_at: new Date(p.now.getTime() + (p.state === "active" ? SESSION_RULES.absoluteHours * H : SESSION_RULES.pendingMinutes * 60_000)),
      revoked_at: null,
      ip: p.ip,
      user_agent: p.userAgent?.slice(0, 300) ?? null,
      amr: p.amr,
    })
    .execute();
  return token;
}

/** Look up a live session for an active user, and slide its idle window. */
export async function getSession(db: Kysely<PlatformDb>, token: string | undefined, now: Date): Promise<SessionInfo | null> {
  if (!token || token.length > 100) return null;
  const idHash = sha256(token);
  const s = await db
    .selectFrom("session")
    .innerJoin("app_user", "app_user.id", "session.user_id")
    .select(["session.id_hash", "session.user_id", "session.state", "session.amr", "session.last_seen_at", "session.absolute_expires_at", "session.revoked_at", "app_user.active"])
    .where("session.id_hash", "=", idHash)
    .executeTakeFirst();
  if (!s || s.revoked_at || !s.active) return null;
  if (s.absolute_expires_at <= now) return null;
  if (s.last_seen_at.getTime() + SESSION_RULES.idleHours * H <= now.getTime()) return null;
  if (now.getTime() - s.last_seen_at.getTime() > SESSION_RULES.touchSeconds * 1000) {
    await db.updateTable("session").set({ last_seen_at: now }).where("id_hash", "=", idHash).execute();
  }
  return { idHash, userId: s.user_id, state: s.state, amr: s.amr };
}

export async function revokeSession(db: Kysely<PlatformDb>, idHash: Buffer, now: Date): Promise<void> {
  await db.updateTable("session").set({ revoked_at: now }).where("id_hash", "=", idHash).where("revoked_at", "is", null).execute();
}

/** Ends every session and trusted device of a user (deactivation, PLT-04). */
export async function revokeUser(db: Kysely<PlatformDb>, userId: string, now: Date): Promise<void> {
  await db.updateTable("session").set({ revoked_at: now }).where("user_id", "=", userId).where("revoked_at", "is", null).execute();
  await db.updateTable("trusted_device").set({ revoked_at: now }).where("user_id", "=", userId).where("revoked_at", "is", null).execute();
}

export async function trustDevice(db: Kysely<PlatformDb>, p: { userId: string; secrets: string[]; userAgent: string | null; now: Date }): Promise<string> {
  const token = randomToken(32);
  await db
    .insertInto("trusted_device")
    .values({
      user_id: p.userId,
      token_mac: hmac(p.secrets[0]!, token),
      created_at: p.now,
      expires_at: new Date(p.now.getTime() + SESSION_RULES.deviceDays * 24 * H),
      revoked_at: null,
      user_agent: p.userAgent?.slice(0, 300) ?? null,
    })
    .execute();
  return token;
}

export async function isTrustedDevice(db: Kysely<PlatformDb>, p: { userId: string; token: string | undefined; secrets: string[]; now: Date }): Promise<boolean> {
  if (!p.token || p.token.length > 100) return false;
  const token = p.token;
  const macs = p.secrets.map((s) => hmac(s, token));
  const row = await db
    .selectFrom("trusted_device")
    .select("id")
    .where("token_mac", "in", macs)
    .where("user_id", "=", p.userId)
    .where("revoked_at", "is", null)
    .where("expires_at", ">", p.now)
    .executeTakeFirst();
  return !!row;
}

/** CSRF token derived from the session, so it needs no storage. */
export function csrfToken(secret: string, idHash: Buffer): string {
  return hmac(secret, `csrf:${idHash.toString("hex")}`).toString("base64url");
}
