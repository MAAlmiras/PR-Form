/**
 * Company settings versions, mailboxes, departments and projects (PLT-03, PLT-10, PLT-15),
 * plus the database grants that keep history tables unchangeable (B1A-SEC-02).
 */
import { randomUUID } from "node:crypto";
import type { FastifyInstance } from "fastify";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { buildApp } from "../src/app.js";
import { audit, verifyAuditChain } from "../src/shared/audit.js";
import { dispatchOutbox, recordEvent } from "../src/shared/events.js";
import { MemoryTransport } from "../src/shared/mail.js";
import { createSession, csrfToken } from "../src/modules/platform/sessions.js";
import { registerUser } from "../src/modules/platform/users.js";
import { sha256 } from "../src/shared/crypto.js";
import { APP_URL, clock, createTestDb, TENANT, type TestDb, testConfig } from "./helpers.js";

let t: TestDb;
let app: FastifyInstance;
const c = clock();
let lzId: string;
let amId: string;
const admin = { cookie: "", csrf: "" };
const store = { cookie: "", csrf: "" };

async function sessionFor(userId: string) {
  const token = await createSession(t.dbs.platform, { userId, state: "active", amr: ["mfa"], ip: null, userAgent: null, now: c.now() });
  return { cookie: `__Host-almiras-sid=${token}`, csrf: csrfToken("s".repeat(40), sha256(token)) };
}
const call = (who: { cookie: string; csrf: string }, method: "GET" | "POST" | "PUT", url: string, payload?: object) =>
  app.inject({ method, url, payload, headers: { cookie: who.cookie, origin: APP_URL, "x-csrf-token": who.csrf } });

beforeAll(async () => {
  t = await createTestDb();
  app = await buildApp({ config: testConfig(t), dbs: t.dbs, mail: new MemoryTransport(), now: c.now });
  lzId = (await t.dbs.platform.selectFrom("company").select("id").where("code", "=", "LZ").executeTakeFirstOrThrow()).id;
  amId = (await t.dbs.platform.selectFrom("company").select("id").where("code", "=", "AM").executeTakeFirstOrThrow()).id;
  const a = await registerUser(t.dbs.platform, TENANT, { entraObjectId: randomUUID(), email: "admin@example.test", displayName: "Admin", jobTitle: null, locale: "en", roles: ["super_admin"], companyIds: [amId] }, { userId: null }, ["example.test"]);
  const s = await registerUser(t.dbs.platform, TENANT, { entraObjectId: randomUUID(), email: "store@example.test", displayName: "Store", jobTitle: null, locale: "ar", roles: ["store_manager"], companyIds: [lzId] }, { userId: null }, ["example.test"]);
  Object.assign(admin, await sessionFor(a));
  Object.assign(store, await sessionFor(s));
});
afterAll(async () => {
  await app?.close();
  await t?.close();
});

describe("company settings (PLT-03)", () => {
  it("a change creates a new version and keeps the old one", async () => {
    const before = (await call(admin, "GET", `/api/platform/companies/${lzId}/settings`)).json();
    expect(before.version).toBe(2);
    const r = await call(admin, "POST", `/api/platform/companies/${lzId}/settings`, { colorAccent: "#123456", procurementEnabled: false });
    expect(r.statusCode).toBe(201);
    expect(r.json().version).toBe(3);
    const after = (await call(admin, "GET", `/api/platform/companies/${lzId}/settings`)).json();
    expect(after).toMatchObject({ version: 3, color_accent: "#123456", procurement_enabled: false, cr_number: "7014884485" });
    const v2 = await t.dbs.platform.selectFrom("company_settings").select("color_accent").where("company_id", "=", lzId).where("version", "=", 2).executeTakeFirstOrThrow();
    expect(v2.color_accent).toBe("#df5323");
  });

  it("rejects bad values and non-admins", async () => {
    expect((await call(admin, "POST", `/api/platform/companies/${lzId}/settings`, { colorAccent: "red" })).statusCode).toBe(400);
    expect((await call(admin, "POST", `/api/platform/companies/${lzId}/settings`, {})).statusCode).toBe(400);
    expect((await call(store, "POST", `/api/platform/companies/${lzId}/settings`, { colorAccent: "#000000" })).statusCode).toBe(403);
  });

  it("a user only reads settings of their own companies", async () => {
    expect((await call(store, "GET", `/api/platform/companies/${lzId}/settings`)).statusCode).toBe(200);
    expect((await call(store, "GET", `/api/platform/companies/${amId}/settings`)).statusCode).toBe(404);
  });

  it("parallel changes get distinct versions", async () => {
    const rs = await Promise.all(["#111111", "#222222", "#333333"].map((col) => call(admin, "POST", `/api/platform/companies/${amId}/settings`, { colorTint: col })));
    expect(rs.map((r) => r.json().version).sort()).toEqual([2, 3, 4]);
  });
});

describe("mailboxes (D-103)", () => {
  it("are versioned and must be in the group's domains", async () => {
    expect((await call(admin, "GET", "/api/platform/settings/mailboxes")).json()).toMatchObject({ erp: "erp@almiras.com", version: 1 });
    expect((await call(admin, "PUT", "/api/platform/settings/mailboxes", { erp: "erp@gmail.com", pr: "pr@example.test", store: "store@example.test" })).statusCode).toBe(400);
    const ok = await call(admin, "PUT", "/api/platform/settings/mailboxes", { erp: "erp@example.test", pr: "pr@example.test", store: "store@example.test" });
    expect(ok.json().version).toBe(2);
  });
});

describe("departments and projects (PLT-15)", () => {
  it("are created by the super admin, listed per company and switched off", async () => {
    const d = await call(admin, "POST", "/api/platform/departments", { companyId: lzId, nameEn: "Projects", nameAr: "المشاريع" });
    expect(d.statusCode).toBe(201);
    const p = await call(admin, "POST", "/api/platform/projects", { companyId: lzId, number: "P-101", nameEn: "Tower A", nameAr: "البرج أ" });
    expect(p.statusCode).toBe(201);
    expect((await call(admin, "POST", "/api/platform/projects", { companyId: lzId, number: "P-101", nameEn: "x", nameAr: "x" })).statusCode).toBe(409);
    await call(admin, "POST", "/api/platform/projects", { companyId: amId, number: "H-1", nameEn: "HQ", nameAr: "المقر" });
    const seen = (await call(store, "GET", "/api/platform/projects")).json();
    expect(seen.map((x: { number: string }) => x.number)).toEqual(["P-101"]);
    expect((await call(admin, "POST", `/api/platform/projects/${p.json().id}/deactivate`, {})).json()).toEqual({ ok: true });
    expect((await call(admin, "POST", `/api/platform/projects/${p.json().id}/deactivate`, {})).statusCode).toBe(404);
  });
});

describe("history tables cannot be edited in place (B1A-SEC-02)", () => {
  it("the application role cannot rewrite settings, versions or migration records", async () => {
    const client = new pg.Client({ connectionString: t.urls.platform.app });
    await client.connect();
    try {
      for (const q of [
        "UPDATE company_settings SET color_accent = '#000000'",
        "UPDATE platform_setting SET value = '{}'",
        "UPDATE company SET name_en = 'x'",
        "UPDATE schema_migration SET checksum = 'x'",
        "UPDATE user_role SET role = 'super_admin'",
        "UPDATE app_user SET email = 'x@evil.test'",
        "UPDATE session SET user_id = user_id",
        "UPDATE department SET name_en = 'x'",
      ]) {
        await expect(client.query(q), q).rejects.toThrow(/permission denied/);
      }
      await client.query("UPDATE user_role SET revoked_at = revoked_at WHERE false");
      await client.query("UPDATE department SET active = active WHERE false");
    } finally {
      await client.end();
    }
  });
});

describe("audit and outbox details (B1A-ENG-04, B1A-ENG-01)", () => {
  it("an audit entry with a date in its details still verifies after the jsonb round trip", async () => {
    await t.dbs.platform.transaction().execute((trx) => audit(trx, { action: "test.date", entityType: "test", details: { at: new Date("2026-12-07T08:00:00Z"), skip: undefined } as unknown as Record<string, unknown> }));
    expect((await verifyAuditChain(t.dbs.platform)).ok).toBe(true);
  });

  it("two dispatchers deliver each row once", async () => {
    for (let i = 0; i < 10; i++) await t.dbs.store.transaction().execute((trx) => recordEvent(trx, { aggregateType: "item", aggregateId: `i${i}`, type: "store.test.once", payload: {} }));
    const seen: string[] = [];
    const h = { "store.test.once": async (p: unknown) => { seen.push((p as { id: string }).id); await new Promise((r) => setTimeout(r, 5)); } };
    await Promise.all([dispatchOutbox(t.dbs.store, h, { batch: 10 }), dispatchOutbox(t.dbs.store, h, { batch: 10 })]);
    expect(seen.length).toBe(10);
    expect(new Set(seen).size).toBe(10);
  });

  it("one aggregate's events are delivered in order, even when the first one fails", async () => {
    await t.dbs.store.transaction().execute(async (trx) => {
      await recordEvent(trx, { aggregateType: "reservation", aggregateId: "r1", type: "store.test.first", payload: {} });
      await recordEvent(trx, { aggregateType: "reservation", aggregateId: "r1", type: "store.test.second", payload: {} });
    });
    const order: string[] = [];
    let fail = true;
    const h = {
      "store.test.first": async () => {
        if (fail) throw new Error("down");
        order.push("first");
      },
      "store.test.second": async () => {
        order.push("second");
      },
    };
    let now = new Date(Date.now() + 1000); // outbox rows are stamped with the real clock
    await dispatchOutbox(t.dbs.store, h, { now });
    expect(order).toEqual([]);
    fail = false;
    now = new Date(now.getTime() + 3600_000);
    await dispatchOutbox(t.dbs.store, h, { now });
    await dispatchOutbox(t.dbs.store, h, { now });
    expect(order).toEqual(["first", "second"]);
  });

  it("a slow handler times out and is retried later", async () => {
    await t.dbs.store.transaction().execute((trx) => recordEvent(trx, { aggregateType: "x", aggregateId: "slow", type: "store.test.slow", payload: {} }));
    const r = await dispatchOutbox(t.dbs.store, { "store.test.slow": () => new Promise((res) => setTimeout(res, 200)) }, { timeoutMs: 20, now: new Date(Date.now() + 1000) });
    expect(r.failed).toBe(1);
  });
});
