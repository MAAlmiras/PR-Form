import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { bindingHash, CODE_RULES, issueCode, verifyCode } from "../src/modules/platform/codes.js";
import { createSession, getSession, revokeUser } from "../src/modules/platform/sessions.js";
import { registerUser } from "../src/modules/platform/users.js";
import { clock, createTestDb, HOUR, MIN, TENANT, type TestDb } from "./helpers.js";

let t: TestDb;
let userId: string;
const peppers = ["p".repeat(40)];

beforeAll(async () => {
  t = await createTestDb();
  const lz = await t.dbs.platform.selectFrom("company").select("id").where("code", "=", "LZ").executeTakeFirstOrThrow();
  userId = await registerUser(t.dbs.platform, TENANT,
    { entraObjectId: "22222222-2222-4222-8222-222222222222", email: "applicant@example.test", displayName: "Applicant", jobTitle: null, locale: "ar", roles: ["applicant"], companyIds: [lz.id] },
    { userId: null }, ["example.test"]);
});
afterAll(async () => {
  await t?.close();
});

const bind = (action: string) => bindingHash(userId, "sign", { revision: "LZ-PR-2026-0001/01", action });

describe("email codes (PLT-08, SEC-03)", () => {
  it("accepts the right code once, for the right document and action only", async () => {
    const c = clock();
    const issued = await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() });
    if (!issued.ok) throw new Error("not issued");
    expect(issued.code).toMatch(/^\d{6}$/);
    expect(await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("approve"), code: issued.code, peppers, now: c.now() })).toEqual({ ok: false, reason: "none" });
    expect(await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: issued.code, peppers, now: c.now() })).toEqual({ ok: true });
    expect((await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: issued.code, peppers, now: c.now() })).ok).toBe(false);
  });

  it("stores no code in clear", async () => {
    const rows = await t.dbs.platform.selectFrom("email_code").selectAll().where("user_id", "=", userId).execute();
    for (const r of rows) expect(r.code_mac.length).toBe(32);
  });

  it("expires after 10 minutes", async () => {
    const c = clock(new Date("2026-12-07T10:00:00Z"));
    const issued = await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() });
    if (!issued.ok) throw new Error("not issued");
    c.advance(CODE_RULES.ttlMinutes * MIN + 1);
    expect(await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: issued.code, peppers, now: c.now() })).toEqual({ ok: false, reason: "expired" });
  });

  it("refuses a resend within 30 seconds and cancels the previous code", async () => {
    const c = clock(new Date("2026-12-07T12:00:00Z"));
    const first = await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() });
    c.advance(10_000);
    expect(await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() })).toMatchObject({ ok: false, reason: "too_soon" });
    c.advance(25_000);
    const second = await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() });
    if (!first.ok || !second.ok) throw new Error("not issued");
    if (first.code !== second.code) {
      expect((await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: first.code, peppers, now: c.now() })).ok).toBe(false);
    }
    expect((await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: second.code, peppers, now: c.now() })).ok).toBe(true);
  });

  it("allows at most 5 codes an hour", async () => {
    const c = clock(new Date("2026-12-07T14:00:00Z"));
    for (let i = 0; i < 5; i++) {
      expect((await issueCode(t.dbs.platform, { userId, purpose: "device", binding: "b", peppers, now: c.now() })).ok).toBe(true);
      c.advance(31_000);
    }
    expect(await issueCode(t.dbs.platform, { userId, purpose: "device", binding: "b", peppers, now: c.now() })).toMatchObject({ ok: false, reason: "hourly_limit" });
    c.advance(HOUR);
    expect((await issueCode(t.dbs.platform, { userId, purpose: "device", binding: "b", peppers, now: c.now() })).ok).toBe(true);
  });

  it("locks signing for 15 minutes after 5 wrong tries", async () => {
    const c = clock(new Date("2026-12-07T16:00:00Z"));
    const issued = await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() });
    if (!issued.ok) throw new Error("not issued");
    const wrong = issued.code === "000000" ? "111111" : "000000";
    for (let i = 0; i < 4; i++) {
      expect(await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: wrong, peppers, now: c.now() })).toEqual({ ok: false, reason: "invalid" });
    }
    expect(await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: wrong, peppers, now: c.now() })).toMatchObject({ ok: false, reason: "locked" });
    expect(await verifyCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), code: issued.code, peppers, now: c.now() })).toMatchObject({ ok: false, reason: "locked" });
    expect(await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() })).toMatchObject({ ok: false, reason: "locked" });
    c.advance(CODE_RULES.lockMinutes * MIN + 1);
    expect((await issueCode(t.dbs.platform, { userId, purpose: "sign", binding: bind("sign"), peppers, now: c.now() })).ok).toBe(true);
  });

  it("accepts a code hashed with an older pepper after rotation", async () => {
    const c = clock(new Date("2026-12-08T08:00:00Z"));
    const issued = await issueCode(t.dbs.platform, { userId, purpose: "delegation", binding: "x", peppers, now: c.now() });
    if (!issued.ok) throw new Error("not issued");
    expect(await verifyCode(t.dbs.platform, { userId, purpose: "delegation", binding: "x", code: issued.code, peppers: ["n".repeat(40), ...peppers], now: c.now() })).toEqual({ ok: true });
  });
});

describe("sessions (SEC-09)", () => {
  it("ends after 8 idle hours", async () => {
    const c = clock();
    const token = await createSession(t.dbs.platform, { userId, state: "active", amr: [], ip: null, userAgent: null, now: c.now() });
    c.advance(7 * HOUR);
    expect(await getSession(t.dbs.platform, token, c.now())).not.toBeNull();
    c.advance(8 * HOUR + 1);
    expect(await getSession(t.dbs.platform, token, c.now())).toBeNull();
  });

  it("ends after 12 hours even when active", async () => {
    const c = clock();
    const token = await createSession(t.dbs.platform, { userId, state: "active", amr: [], ip: null, userAgent: null, now: c.now() });
    for (let i = 0; i < 11; i++) {
      c.advance(HOUR);
      expect(await getSession(t.dbs.platform, token, c.now())).not.toBeNull();
    }
    c.advance(HOUR);
    expect(await getSession(t.dbs.platform, token, c.now())).toBeNull();
  });

  it("stores only a hash of the cookie and ends on revocation", async () => {
    const c = clock();
    const token = await createSession(t.dbs.platform, { userId, state: "active", amr: [], ip: null, userAgent: null, now: c.now() });
    const raw = await t.dbs.platform.selectFrom("session").select("id_hash").execute();
    expect(raw.every((r) => !r.id_hash.toString("utf8").includes(token))).toBe(true);
    await revokeUser(t.dbs.platform, userId, c.now());
    expect(await getSession(t.dbs.platform, token, c.now())).toBeNull();
  });
});
