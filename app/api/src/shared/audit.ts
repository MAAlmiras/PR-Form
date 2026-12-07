/**
 * Audit trail (PLT-12, SEC-07): insert-only, hash chained. Each entry's hash covers the previous hash and
 * the canonical form of the entry. Inserts take a transaction-scoped advisory lock so the chain never forks.
 */
import { type Kysely, sql, type Transaction } from "kysely";
import { canonicalJson } from "./canonical.js";
import { sha256Hex } from "./crypto.js";
import type { PlatformDb } from "./db.js";

export const GENESIS = "0".repeat(64);
const CHAIN_LOCK = 727_101;

export interface AuditEntry {
  action: string;
  entityType: string;
  entityId?: string | null;
  companyId?: string | null;
  actorUserId?: string | null;
  onBehalfOfUserId?: string | null;
  details?: Record<string, unknown>;
  ip?: string | null;
  userAgent?: string | null;
}

interface Row {
  occurred_at: Date;
  actor_user_id: string | null;
  on_behalf_of_user_id: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  company_id: string | null;
  details: unknown;
  ip: string | null;
  user_agent: string | null;
}

function entryHash(prev: string, r: Row): string {
  const body = canonicalJson({
    occurredAt: r.occurred_at.toISOString(),
    actor: r.actor_user_id,
    onBehalfOf: r.on_behalf_of_user_id,
    action: r.action,
    entityType: r.entity_type,
    entityId: r.entity_id,
    companyId: r.company_id,
    details: r.details,
    ip: r.ip,
    userAgent: r.user_agent,
  });
  return sha256Hex(`${prev}\n${body}`);
}

/** Write an audit entry inside the caller's transaction. */
export async function audit(trx: Transaction<PlatformDb>, e: AuditEntry, now = new Date()): Promise<void> {
  await sql`SELECT pg_advisory_xact_lock(${CHAIN_LOCK})`.execute(trx);
  const last = await trx.selectFrom("audit_log").select("hash").orderBy("id", "desc").limit(1).executeTakeFirst();
  const prev = last?.hash ?? GENESIS;
  const row: Row = {
    occurred_at: new Date(Math.floor(now.getTime())),
    actor_user_id: e.actorUserId ?? null,
    on_behalf_of_user_id: e.onBehalfOfUserId ?? null,
    action: e.action,
    entity_type: e.entityType,
    entity_id: e.entityId ?? null,
    company_id: e.companyId ?? null,
    // Hash exactly what jsonb will store and give back (dates become strings, undefined disappears).
    details: JSON.parse(JSON.stringify(e.details ?? {})),
    ip: e.ip ?? null,
    user_agent: e.userAgent ?? null,
  };
  await trx
    .insertInto("audit_log")
    .values({ ...row, details: JSON.stringify(row.details), prev_hash: prev, hash: entryHash(prev, row) })
    .execute();
}

/** Write an audit entry in its own transaction. */
export async function auditNow(db: Kysely<PlatformDb>, e: AuditEntry): Promise<void> {
  await db.transaction().execute((trx) => audit(trx, e));
}

/** Walk the whole chain; returns the first broken entry, or null when intact. */
export async function verifyAuditChain(db: Kysely<PlatformDb>): Promise<{ ok: boolean; checked: number; brokenAt: string | null; head: string }> {
  let prev = GENESIS;
  let checked = 0;
  let lastId = "0";
  for (;;) {
    const rows = await db.selectFrom("audit_log").selectAll().where("id", ">", lastId).orderBy("id").limit(1000).execute();
    if (!rows.length) break;
    for (const r of rows) {
      if (r.prev_hash !== prev || entryHash(prev, r) !== r.hash) return { ok: false, checked, brokenAt: r.id, head: prev };
      prev = r.hash;
      checked++;
      lastId = r.id;
    }
  }
  return { ok: true, checked, brokenAt: null, head: prev };
}
