import { randomUUID } from "node:crypto";
import { sql } from "kysely";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { audit, verifyAuditChain } from "../src/shared/audit.js";
import { consumeOnce, dispatchOutbox, recordEvent } from "../src/shared/events.js";
import { migrate } from "../src/shared/migrate.js";
import { ADMIN_URL, createTestDb, type TestDb } from "./helpers.js";

let t: TestDb;
beforeAll(async () => {
  t = await createTestDb();
});
afterAll(async () => {
  await t?.close();
});

async function connect(url: string) {
  const c = new pg.Client({ connectionString: url });
  await c.connect();
  return c;
}

describe("databases and roles (SEC-10)", () => {
  it("seeds the eight companies with their codes", async () => {
    const codes = (await t.dbs.platform.selectFrom("company").select("code").orderBy("code").execute()).map((r) => r.code);
    expect(codes).toEqual(["AM", "EL", "LD", "LF", "LZ", "SH", "SJ", "ZE"]);
    const lz = await t.dbs.platform.selectFrom("company_settings").innerJoin("company", "company.id", "company_settings.company_id")
      .select(["cr_number", "version"]).where("company.code", "=", "LZ").orderBy("version", "desc").executeTakeFirstOrThrow();
    expect(lz).toEqual({ cr_number: "7014884485", version: 2 });
  });

  it("re-running migrations applies nothing", async () => {
    expect(await migrate("platform", t.urls.platform.owner)).toEqual([]);
  });

  it("one module's role cannot connect to another module's database", async () => {
    const storeAsPlatform = new URL(t.urls.platform.app);
    storeAsPlatform.pathname = `/${t.prefix}store`;
    await expect(connect(storeAsPlatform.toString())).rejects.toThrow(/permission denied/);
  });

  it("the application role cannot delete anything", async () => {
    const c = await connect(t.urls.platform.app);
    try {
      await expect(c.query("DELETE FROM company WHERE code = 'SH'")).rejects.toThrow(/permission denied/);
      await expect(c.query("CREATE TABLE x (id int)")).rejects.toThrow(/permission denied/);
    } finally {
      await c.end();
    }
  });
});

describe("audit trail (PLT-12, SEC-07)", () => {
  it("chains entries and verifies end to end", async () => {
    for (let i = 0; i < 5; i++) await t.dbs.platform.transaction().execute((trx) => audit(trx, { action: "test.entry", entityType: "test", details: { i: String(i) } }));
    const res = await verifyAuditChain(t.dbs.platform);
    expect(res.ok).toBe(true);
    expect(res.checked).toBeGreaterThanOrEqual(5);
  });

  it("concurrent writers never fork the chain", async () => {
    await Promise.all(Array.from({ length: 20 }, (_, i) => t.dbs.platform.transaction().execute((trx) => audit(trx, { action: "test.parallel", entityType: "test", details: { i: String(i) } }))));
    expect((await verifyAuditChain(t.dbs.platform)).ok).toBe(true);
  });

  it("the application cannot update or delete audit rows", async () => {
    const c = await connect(t.urls.platform.app);
    try {
      await expect(c.query("UPDATE audit_log SET action = 'x'")).rejects.toThrow(/permission denied/);
      await expect(c.query("DELETE FROM audit_log")).rejects.toThrow(/permission denied/);
    } finally {
      await c.end();
    }
  });

  it("the owner is blocked by the trigger", async () => {
    const c = await connect(t.urls.platform.owner);
    try {
      await expect(c.query("UPDATE audit_log SET action = 'x'")).rejects.toThrow(/insert-only/);
      await expect(c.query("TRUNCATE audit_log")).rejects.toThrow(/insert-only/);
    } finally {
      await c.end();
    }
  });

  it("detects tampering done around the trigger by a superuser", async () => {
    const u = new URL(ADMIN_URL);
    u.pathname = `/${t.prefix}platform`;
    const c = await connect(u.toString());
    try {
      await c.query("ALTER TABLE audit_log DISABLE TRIGGER audit_log_insert_only");
      await c.query("UPDATE audit_log SET details = '{\"i\":\"9\"}' WHERE id = (SELECT min(id) + 1 FROM audit_log)");
      await c.query("ALTER TABLE audit_log ENABLE TRIGGER audit_log_insert_only");
    } finally {
      await c.end();
    }
    const res = await verifyAuditChain(t.dbs.platform);
    expect(res.ok).toBe(false);
    expect(res.brokenAt).not.toBeNull();
  });
});

describe("business events, outbox and inbox (section 9)", () => {
  it("numbers events per aggregate and refuses changes", async () => {
    const agg = randomUUID();
    await t.dbs.store.transaction().execute(async (trx) => {
      await recordEvent(trx, { aggregateType: "item", aggregateId: agg, type: "store.test.a", payload: {} });
      await recordEvent(trx, { aggregateType: "item", aggregateId: agg, type: "store.test.b", payload: {} });
    });
    const seqs = await t.dbs.store.selectFrom("business_event").select("aggregate_seq").where("aggregate_id", "=", agg).orderBy("aggregate_seq").execute();
    expect(seqs.map((s) => s.aggregate_seq)).toEqual([1, 2]);
    await expect(sql`UPDATE business_event SET type = 'x'`.execute(t.dbs.store)).rejects.toThrow(/permission denied/);
  });

  it("parallel writers on one aggregate get distinct sequence numbers", async () => {
    const agg = randomUUID();
    await Promise.all(Array.from({ length: 10 }, () => t.dbs.store.transaction().execute((trx) => recordEvent(trx, { aggregateType: "item", aggregateId: agg, type: "store.test.p", payload: {} }))));
    const seqs = (await t.dbs.store.selectFrom("business_event").select("aggregate_seq").where("aggregate_id", "=", agg).orderBy("aggregate_seq").execute()).map((s) => s.aggregate_seq);
    expect(seqs).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
  });

  it("delivers, retries with back-off and alerts after 5 failures", async () => {
    await t.dbs.procurement.transaction().execute((trx) => recordEvent(trx, { aggregateType: "request", aggregateId: "r1", type: "procurement.test.fail", payload: {} }));
    const alerts: number[] = [];
    let now = new Date(Date.now() + 1000); // outbox rows are stamped with the real clock
    for (let i = 0; i < 5; i++) {
      await dispatchOutbox(t.dbs.procurement, { "procurement.test.fail": async () => { throw new Error("down"); } }, { now, onAlert: (_t, a) => alerts.push(a) });
      now = new Date(now.getTime() + 2 * 3600_000);
    }
    expect(alerts).toEqual([5]);
    const res = await dispatchOutbox(t.dbs.procurement, { "procurement.test.fail": async () => {} }, { now });
    expect(res.delivered).toBe(1);
  });

  it("an event consumed twice is applied once", async () => {
    const id = randomUUID();
    let applied = 0;
    expect(await consumeOnce(t.dbs.store, "store.test", id, async () => { applied++; })).toBe(true);
    expect(await consumeOnce(t.dbs.store, "store.test", id, async () => { applied++; })).toBe(false);
    expect(applied).toBe(1);
  });
});
