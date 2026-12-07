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
    await t.insertInto("outbox").values({ event_id: id, topic: e.type, payload: JSON.stringify(envelope), last_error: null, delivered_at: null }).execute();
  }
  return id;
}

/** Queue a job that is not a business event (for example an email). Never put secrets in the payload. */
export async function enqueue<DB extends EventTables>(trx: Transaction<DB> | Kysely<DB>, topic: string, payload: Record<string, unknown>): Promise<void> {
  const t = trx as unknown as Kysely<EventTables>;
  await t.insertInto("outbox").values({ event_id: null, topic, payload: JSON.stringify(payload), last_error: null, delivered_at: null }).execute();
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
export const backoffSeconds = (attempts: number) => Math.min(3600, 2 ** attempts * 5);

/**
 * Deliver due outbox rows. Rows are claimed with FOR UPDATE SKIP LOCKED, so several workers can run.
 * Returns how many were delivered and how many failed.
 */
export async function dispatchOutbox<DB extends EventTables>(
  db: Kysely<DB>,
  handlers: Record<string, OutboxHandler>,
  opts: { batch?: number; now?: Date; onAlert?: (topic: string, attempts: number, error: string) => void } = {},
): Promise<{ delivered: number; failed: number }> {
  const k = db as unknown as Kysely<EventTables>;
  const now = opts.now ?? new Date();
  let delivered = 0;
  let failed = 0;
  await k.transaction().execute(async (trx) => {
    const rows = await trx
      .selectFrom("outbox")
      .selectAll()
      .where("delivered_at", "is", null)
      .where("available_at", "<=", now)
      .orderBy("id")
      .limit(opts.batch ?? 20)
      .forUpdate()
      .skipLocked()
      .execute();
    for (const r of rows) {
      const h = handlers[r.topic] ?? handlers["*"];
      try {
        if (!h) throw new Error(`no handler for ${r.topic}`);
        await h(r.payload, r.topic);
        await trx.updateTable("outbox").set({ delivered_at: now, last_error: null }).where("id", "=", r.id).execute();
        delivered++;
      } catch (e) {
        const attempts = r.attempts + 1;
        const msg = (e as Error).message.slice(0, 500);
        await trx
          .updateTable("outbox")
          .set({ attempts, last_error: msg, available_at: new Date(now.getTime() + backoffSeconds(attempts) * 1000) })
          .where("id", "=", r.id)
          .execute();
        if (attempts === ALERT_AFTER_ATTEMPTS) opts.onAlert?.(r.topic, attempts, msg);
        failed++;
      }
    }
  });
  return { delivered, failed };
}
