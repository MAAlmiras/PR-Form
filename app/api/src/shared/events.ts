/**
 * Business events, outbox and inbox (PRD section 9). An event is recorded in the same transaction as the
 * state change it describes; the outbox delivers it later; consumers record it in their inbox so a replay
 * changes nothing.
 */
import { randomUUID } from "node:crypto";
import { type Kysely, sql, type Transaction } from "kysely";
import type { EventTables } from "./db.js";

export interface NewEvent {
  aggregateType: string;
  aggregateId: string;
  type: string;
  schemaVersion?: number;
  payload: Record<string, unknown>;
  actorUserId?: string | null;
  /** Publish to other modules through the outbox (default true). */
  publish?: boolean;
}

export async function recordEvent<DB extends EventTables>(trx: Transaction<DB>, e: NewEvent, now = new Date()): Promise<string> {
  const t = trx as unknown as Transaction<EventTables>;
  // Lock the aggregate's sequence so two writers cannot take the same number.
  await sql`SELECT pg_advisory_xact_lock(hashtextextended(${`${e.aggregateType}:${e.aggregateId}`}, 0))`.execute(t);
  const last = await t
    .selectFrom("business_event")
    .select((eb) => eb.fn.max("aggregate_seq").as("max"))
    .where("aggregate_type", "=", e.aggregateType)
    .where("aggregate_id", "=", e.aggregateId)
    .executeTakeFirst();
  const id = randomUUID();
  const seq = Number(last?.max ?? 0) + 1;
  const envelope = {
    id,
    aggregateType: e.aggregateType,
    aggregateId: e.aggregateId,
    aggregateSeq: seq,
    type: e.type,
    schemaVersion: e.schemaVersion ?? 1,
    occurredAt: now.toISOString(),
    payload: e.payload,
  };
  await t
    .insertInto("business_event")
    .values({
      id,
      aggregate_type: e.aggregateType,
      aggregate_id: e.aggregateId,
      aggregate_seq: seq,
      type: e.type,
      schema_version: envelope.schemaVersion,
      payload: JSON.stringify(e.payload),
      actor_user_id: e.actorUserId ?? null,
      occurred_at: now,
    })
    .execute();
  if (e.publish !== false) {
    await t
      .insertInto("outbox")
      .values({ event_id: id, topic: e.type, payload: JSON.stringify(envelope), last_error: null, delivered_at: null, locked_until: null, aggregate_key: `${e.aggregateType}:${e.aggregateId}` })
      .execute();
  }
  return id;
}

/** Queue a job that is not a business event (for example an email). Never put secrets in the payload. */
export async function enqueue<DB extends EventTables>(trx: Transaction<DB> | Kysely<DB>, topic: string, payload: Record<string, unknown>): Promise<void> {
  const t = trx as unknown as Kysely<EventTables>;
  await t.insertInto("outbox").values({ event_id: null, topic, payload: JSON.stringify(payload), last_error: null, delivered_at: null, locked_until: null, aggregate_key: null }).execute();
}

/** Run `fn` once per (consumer, event); a duplicate delivery is ignored. */
export async function consumeOnce<DB extends EventTables>(
  db: Kysely<DB>,
  consumer: string,
  eventId: string,
  fn: (trx: Transaction<DB>) => Promise<void>,
): Promise<boolean> {
  return db.transaction().execute(async (trx) => {
    const t = trx as unknown as Transaction<EventTables>;
    const res = await t.insertInto("inbox").values({ consumer, event_id: eventId }).onConflict((oc) => oc.doNothing()).executeTakeFirst();
    if (!res.numInsertedOrUpdatedRows || res.numInsertedOrUpdatedRows === 0n) return false;
    await fn(trx);
    return true;
  });
}

export type OutboxHandler = (payload: unknown, topic: string) => Promise<void>;

export const ALERT_AFTER_ATTEMPTS = 5;
export const LEASE_SECONDS = 60;
export const HANDLER_TIMEOUT_MS = 30_000;
export const backoffSeconds = (attempts: number) => Math.min(3600, 2 ** attempts * 5);

function withTimeout<T>(p: Promise<T>, ms: number): Promise<T> {
  let timer: NodeJS.Timeout | undefined;
  return Promise.race([
    p.finally(() => clearTimeout(timer)),
    new Promise<T>((_, reject) => {
      timer = setTimeout(() => reject(new Error(`handler timed out after ${ms} ms`)), ms);
    }),
  ]);
}

/**
 * Deliver due outbox rows.
 * 1. Claim a batch in a short transaction: rows not delivered, due, not leased, and with no earlier
 *    undelivered row for the same aggregate (so one aggregate's events arrive in order). FOR UPDATE SKIP
 *    LOCKED lets several workers run; the lease stops a second worker taking a row whose handler is running.
 * 2. Run each handler outside any transaction, with a timeout, then record success or the retry time.
 */
export async function dispatchOutbox<DB extends EventTables>(
  db: Kysely<DB>,
  handlers: Record<string, OutboxHandler>,
  opts: { batch?: number; now?: Date; timeoutMs?: number; onAlert?: (topic: string, attempts: number, error: string) => void } = {},
): Promise<{ delivered: number; failed: number }> {
  const k = db as unknown as Kysely<EventTables>;
  const now = opts.now ?? new Date();
  const lease = new Date(now.getTime() + LEASE_SECONDS * 1000);
  const claimed = await sql<{ id: string; topic: string; payload: unknown; attempts: number }>`
    UPDATE outbox SET locked_until = ${lease}
    WHERE id IN (
      SELECT o.id FROM outbox o
      WHERE o.delivered_at IS NULL
        AND o.available_at <= ${now}
        AND (o.locked_until IS NULL OR o.locked_until <= ${now})
        AND (o.aggregate_key IS NULL OR NOT EXISTS (
          SELECT 1 FROM outbox e WHERE e.aggregate_key = o.aggregate_key AND e.id < o.id AND e.delivered_at IS NULL))
      ORDER BY o.id
      LIMIT ${opts.batch ?? 20}
      FOR UPDATE SKIP LOCKED)
    RETURNING id, topic, payload, attempts`.execute(k);

  let delivered = 0;
  let failed = 0;
  for (const r of claimed.rows.sort((a, b) => Number(a.id) - Number(b.id))) {
    const h = handlers[r.topic] ?? handlers["*"];
    try {
      if (!h) throw new Error(`no handler for ${r.topic}`);
      await withTimeout(h(r.payload, r.topic), opts.timeoutMs ?? HANDLER_TIMEOUT_MS);
      await k.updateTable("outbox").set({ delivered_at: now, last_error: null, locked_until: null }).where("id", "=", r.id).execute();
      delivered++;
    } catch (e) {
      const attempts = r.attempts + 1;
      const msg = (e as Error).message.slice(0, 500);
      await k
        .updateTable("outbox")
        .set({ attempts, last_error: msg, locked_until: null, available_at: new Date(now.getTime() + backoffSeconds(attempts) * 1000) })
        .where("id", "=", r.id)
        .execute();
      if (attempts === ALERT_AFTER_ATTEMPTS) opts.onAlert?.(r.topic, attempts, msg);
      failed++;
    }
  }
  return { delivered, failed };
}
